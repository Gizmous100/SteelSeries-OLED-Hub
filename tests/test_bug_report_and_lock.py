import json
import logging
import os
import shutil
import tempfile
import unittest
import zipfile
from unittest.mock import MagicMock, patch

import src.bug_report as bug_report
from src.DisplayManager import DisplayManager
from src.SpotifyAPI import SpotifyAPI


class TestBugReport(unittest.TestCase):
    PREFS = {
        "discord_access_token": "abc123SECRETtoken",
        "discord_client_secret": "topsecretvalue",
        "spotify_client_id": "myclientid99",
        "discord_auth_expires": 0,
        "weather_city": "Gdansk",
        "hotkey_monitor": "Key.insert",
        "rgb_color": [1, 2, 3],
    }
    ENV = {"USERPROFILE": r"C:\Users\Jan", "USERNAME": "Jan", "COMPUTERNAME": "DESKTOP-JAN1"}

    def test_redact_preferences(self):
        clean = bug_report.redact_preferences(self.PREFS)
        self.assertEqual(clean["discord_access_token"], "<removed>")
        self.assertEqual(clean["discord_client_secret"], "<removed>")
        self.assertEqual(clean["spotify_client_id"], "<removed>")
        self.assertEqual(clean["discord_auth_expires"], 0)       # empty values stay readable
        self.assertEqual(clean["weather_city"], "<city>")
        self.assertEqual(clean["hotkey_monitor"], "Key.insert")  # "hotkey" is not a secret
        self.assertEqual(clean["rgb_color"], [1, 2, 3])

    def test_scrub_text(self):
        pairs = bug_report.personal_strings(self.PREFS, environ=self.ENV)
        text = (r"Preferences path : C:\Users\Jan\AppData\Roaming\x.json | user jan on DESKTOP-JAN1 "
                "| weather Gdansk | token abc123SECRETtoken")
        out = bug_report.scrub_text(text, pairs)
        self.assertNotIn("Jan", out)
        self.assertNotIn("jan", out)
        self.assertNotIn("Gdansk", out)
        self.assertNotIn("abc123SECRETtoken", out)
        self.assertIn(r"%USERPROFILE%\AppData", out)
        self.assertIn("<computer>", out)

    def test_create_bug_report(self):
        tmp = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, tmp, True)
        app_dir = os.path.join(tmp, "app")
        os.makedirs(app_dir)
        with open(os.path.join(app_dir, "debug.log"), "w", encoding="utf-8") as f:
            f.write(r"[INFO] Preferences path : C:\Users\Jan\AppData\Roaming\SteelSeries OLED Hub\config.json" + "\n")
        manager = MagicMock()
        manager._hid_listener.device_path = r"\\?\hid#vid_1038&pid_227e&mi_03#7&2f9c&0&0000"
        manager._hid_listener.current_battery.return_value = 81
        manager._hid_listener.current_battery_charging.return_value = False
        manager._active_profile_name = "Desktop"
        with patch.object(bug_report, "fetch_app_data_path", lambda content="": os.path.join(app_dir, content)), \
             patch.dict(os.environ, self.ENV):
            path = bug_report.create_bug_report(self.PREFS, manager, dest_dir=os.path.join(tmp, "out"))
        with zipfile.ZipFile(path) as zf:
            self.assertEqual(sorted(zf.namelist()), ["config.json", "debug.log", "system.txt"])
            everything = "".join(zf.read(n).decode("utf-8") for n in zf.namelist())
            config = json.loads(zf.read("config.json"))
            system = zf.read("system.txt").decode("utf-8")
        self.assertEqual(config["discord_access_token"], "<removed>")
        self.assertNotIn("Jan", everything)
        self.assertNotIn("topsecretvalue", everything)
        self.assertIn("VID_1038 PID_227E", system)
        self.assertNotIn("2F9C", system)  # device instance id is not included
        self.assertIn("Headset battery: 81", system)


class TestSessionLockAfk(unittest.TestCase):
    def setUp(self):
        dm = DisplayManager.__new__(DisplayManager)
        dm.user_preferences = MagicMock()
        dm.user_preferences.get_preference.side_effect = lambda k, d=None: {"afk_on_lock": True}.get(k, d)
        dm.steelseries_api = MagicMock()
        dm.steelseries_api.send_frame.return_value = True
        dm._sync_lighting_state = MagicMock()
        dm._frame_lock = __import__("threading").Lock()
        dm._is_afk = False
        dm._afk_by_lock = False
        dm._session_locked = False
        dm._last_lock_check_ms = 0
        dm._last_cursor_move_ms = 0
        dm._last_hook_input_ms = 0
        dm._last_sent_frame = None
        self.dm = dm

    def test_lock_enters_afk_and_unlock_wakes(self):
        dm = self.dm
        with patch("src.DisplayManager.is_workstation_locked", return_value=True), \
             patch("src.DisplayManager.get_last_input_info", return_value=(100, 0)):
            self.assertTrue(dm._poll_session_locked(5000))
            dm._handle_session_lock(5000, (10, 10), True)
        self.assertTrue(dm._is_afk)
        self.assertTrue(dm._afk_by_lock)
        dm.steelseries_api.send_frame.assert_called_once_with([0] * 640)
        dm._sync_lighting_state.assert_called_once()

        with patch("src.DisplayManager.is_workstation_locked", return_value=False):
            self.assertTrue(dm._poll_session_locked(5500))   # read at most once a second
            self.assertFalse(dm._poll_session_locked(6000))
        dm._handle_session_lock(6000, (10, 10), False)
        self.assertFalse(dm._is_afk)
        self.assertFalse(dm._afk_by_lock)
        self.assertEqual((dm._last_cursor_move_ms, dm._last_hook_input_ms), (6000, 6000))  # idle restarts
        self.assertEqual(dm._sync_lighting_state.call_count, 2)

    def test_option_off(self):
        self.dm.user_preferences.get_preference.side_effect = lambda k, d=None: {"afk_on_lock": False}.get(k, d)
        with patch("src.DisplayManager.is_workstation_locked", return_value=True) as locked:
            self.assertFalse(self.dm._poll_session_locked(5000))
            locked.assert_not_called()


class TestSpotifyConfigWarning(unittest.TestCase):
    def test_warns_once(self):
        api = SpotifyAPI.__new__(SpotifyAPI)
        api.client_id, api.client_secret, api.redirect_uri, api.port = "", "", "http://127.0.0.1:2408", 2408
        SpotifyAPI._config_warned = False
        with self.assertLogs("SpotifyAPI", level=logging.WARNING) as logs:
            self.assertFalse(api._check_configuration())
            self.assertFalse(api._check_configuration())
        self.assertEqual(len(logs.records), 1)
        self.assertIn("missing: Client ID, Client Secret", logs.output[0])
        api.client_id, api.client_secret = "id", "secret"
        self.assertTrue(api._check_configuration())


if __name__ == "__main__":
    unittest.main()

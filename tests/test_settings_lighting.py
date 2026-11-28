import tkinter as tk
import unittest
from copy import deepcopy
from unittest.mock import patch

from src.SettingsWindow import SettingsGUI
from src.UserPreferences import UserPreferences


class FakePrefs:
    def __init__(self, **overrides):
        self.preferences = deepcopy(UserPreferences.DEFAULT)
        self.preferences.update(overrides)

    def get_preference(self, key, default=None):
        return self.preferences.get(key, default)

    def save_preferences(self):
        pass


class FakeAPI:
    gg_encrypted_address = ""
    encrypted_address = ""


class FakeManager:
    steelseries_api = FakeAPI()
    _active_profile_name = "World of Warcraft"


class TestLightingPage(unittest.TestCase):
    def setUp(self):
        self.prefs = FakePrefs(
            rgb_enabled=True,
            rgb_color=[1, 2, 3],
            profile_colors={"Old Game": [9, 9, 9], "Dark Profile": [0, 0, 0], "Broken": "red"},
            ui_language="EN",
        )
        self.gui = SettingsGUI(self.prefs, manager=FakeManager())
        try:
            self.gui.root = tk.Tk()
        except tk.TclError as e:  # e.g. a CI runner without a desktop session
            self.skipTest("Tk is not available: %s" % e)
        self.gui.root.withdraw()  # never shown on screen
        self.gui._build_layout()
        self.addCleanup(self._close)

    def _close(self):
        try:
            root = self.gui.root
            for after_id in root.tk.splitlist(root.tk.call("after", "info")):
                root.after_cancel(after_id)  # e.g. the Backups page's deferred list refresh
            root.destroy()
        except Exception:
            pass
        self.gui.root = None

    def _set_mode(self, name, mode):
        self.gui._profile_rows[name]["mode"].set(mode)
        self.gui._on_profile_mode_change(name)

    def test_stored_colours_load_into_rows(self):
        rows = self.gui._profile_rows
        self.assertEqual(set(rows), {"Old Game", "Dark Profile"})  # invalid entry dropped
        self.assertEqual(rows["Old Game"]["mode"].get(), SettingsGUI.PROFILE_MODE_CUSTOM)
        self.assertEqual(rows["Dark Profile"]["mode"].get(), SettingsGUI.PROFILE_MODE_OFF)
        self.assertEqual(rows["Old Game"]["swatch"].cget("text"), "#090909")
        self.assertTrue(self.gui.vars["rgb_enabled"].get())
        self.assertTrue(self.gui.vars["profile_lighting_enabled"].get())

    def test_gg_profiles_edit_and_save(self):
        # GG answers with its profiles (as the worker thread would)
        self.gui._profile_fetch_running = True
        self.gui._profile_queue.put(("ok", ["Desktop", "World of Warcraft", "Old Game"], "Desktop"))
        self.gui._poll_profile_queue()
        self.assertEqual(list(self.gui._profile_rows), ["Desktop", "World of Warcraft", "Old Game", "Dark Profile"])
        self.assertFalse(self.gui._profile_fetch_running)
        self.assertIn("Found 3 profiles", self.gui._profile_status_var.get())
        self.assertEqual(self.gui._active_profile, "World of Warcraft")  # the hub's active profile wins

        # Choosing Custom opens the colour picker
        with patch.object(self.gui, "_ask_color", return_value=[10, 20, 30]) as ask:
            self._set_mode("World of Warcraft", SettingsGUI.PROFILE_MODE_CUSTOM)
            ask.assert_called_once()
        self.assertEqual(self.gui._profile_rows["World of Warcraft"]["swatch"].cget("text"), "#0A141E")

        # A cancelled picker keeps the starting colour (the default colour)
        with patch.object(self.gui, "_ask_color", return_value=None):
            self._set_mode("Desktop", SettingsGUI.PROFILE_MODE_CUSTOM)
        self._set_mode("Old Game", SettingsGUI.PROFILE_MODE_DEFAULT)
        self._set_mode("Dark Profile", SettingsGUI.PROFILE_MODE_OFF)

        with patch.object(self.gui, "_ask_color", return_value=[200, 100, 50]):
            self.gui._pick_default_color()

        self.gui._collect_lighting_prefs()
        self.assertEqual(self.prefs.preferences["rgb_color"], [200, 100, 50])
        self.assertEqual(self.prefs.preferences["profile_colors"], {
            "World of Warcraft": [10, 20, 30],
            "Desktop": [1, 2, 3],
            "Dark Profile": [0, 0, 0],
        })

    def test_gg_unreachable_keeps_saved_profiles(self):
        self.gui._profile_queue.put(("error", "connection refused", None))
        self.gui._poll_profile_queue()
        self.assertIn("not reachable", self.gui._profile_status_var.get())
        self.assertEqual(set(self.gui._profile_rows), {"Old Game", "Dark Profile"})

    def test_add_profile_by_name(self):
        self.gui._new_profile_var.set("  Config 3  ")
        self.gui._add_profile_manual()
        self.assertIn("Config 3", self.gui._profile_rows)
        self.assertEqual(self.gui._new_profile_var.get(), "")
        self.gui._collect_lighting_prefs()
        self.assertEqual(self.prefs.preferences["profile_colors"]["Config 3"], [1, 2, 3])

    def test_lights_off_to_custom_starts_from_visible_colour(self):
        with patch.object(self.gui, "_ask_color", return_value=None):
            self._set_mode("Dark Profile", SettingsGUI.PROFILE_MODE_CUSTOM)
        self.gui._collect_lighting_prefs()
        self.assertEqual(self.prefs.preferences["profile_colors"]["Dark Profile"], [1, 2, 3])


if __name__ == "__main__":
    unittest.main()

import time
import unittest
from unittest.mock import patch
from src.SteelSeriesAPI import SteelSeriesAPI


class TestSteelSeriesAPI(unittest.TestCase):
    def setUp(self):
        # Never register with the real GameSense server: registration wakes the
        # Lighting-Worker, which would push the test colour to the real devices.
        with patch.object(SteelSeriesAPI, "retrieve_address", return_value=None):
            self.api = SteelSeriesAPI(initial_rgb=[255, 0, 0], initial_active=True)
        self.addCleanup(self.api.stop_lighting_worker)
        self.api.address = "http://127.0.0.1:50000"
        self.api.encrypted_address = "https://127.0.0.1:50001"

    def _wait_applied(self, target, timeout=3.0):
        """set_lighting() is non-blocking: wait for the Lighting-Worker to apply it."""
        deadline = time.monotonic() + timeout
        while time.monotonic() < deadline:
            if self.api._applied_target == target:
                return
            time.sleep(0.01)
        self.fail("Lighting-Worker did not apply %r (applied: %r)" % (target, self.api._applied_target))

    def test_send_frame_payload_structure(self):
        frame_bytes = [0] * 640
        with patch.object(self.api, "send_data", return_value=True) as mock_send:
            res = self.api.send_frame(frame_bytes)
            self.assertTrue(res)
            mock_send.assert_called_once()
            endpoint, payload = mock_send.call_args[0]
            self.assertEqual(endpoint, "/game_event")
            self.assertEqual(payload["game"], "STEELSERIES_OLED_HUB")
            self.assertEqual(payload["event"], "UPDATE")
            self.assertIn("frame", payload["data"])
            self.assertIn("image-data-128x40", payload["data"]["frame"])
            self.assertEqual(len(payload["data"]["frame"]["image-data-128x40"]), 640)

    def test_set_lighting_state_transitions(self):
        # Initial active is True
        self.assertTrue(self.api._lighting_active)

        with patch.object(self.api, "send_data", return_value=True) as mock_send, \
             patch.object(self.api, "_redeploy_engine_active_configs") as mock_redeploy:

            # Turn lighting off (enter AFK mode)
            res_off = self.api.set_lighting(False)
            self.assertTrue(res_off)
            self.assertFalse(self.api._lighting_active)
            self._wait_applied(("black",))
            self.assertTrue(mock_send.called)
            off_events = [c[0][1] for c in mock_send.call_args_list
                          if c[0][0] == "/game_event" and c[0][1].get("event") == "LIGHTING"]
            self.assertEqual(off_events[-1]["data"]["value"], 0)

            # Turn lighting back on (wake from AFK)
            # Since _rgb_enabled=True and _rgb_color != (0,0,0), this sends
            # lighting event value=1 with user color instead of redeploying.
            res_on = self.api.set_lighting(True)
            self.assertTrue(res_on)
            self.assertTrue(self.api._lighting_active)
            self._wait_applied(("color", (255, 0, 0)))

            # Re-requesting the applied state sends nothing (AGENTS.md: transitions only)
            sent_before = mock_send.call_count
            self.api.set_lighting(True)
            time.sleep(0.2)
            self.assertEqual(mock_send.call_count, sent_before)

            # Verify the lighting event was sent (value=1 = user color wake)
            lighting_calls = [c for c in mock_send.call_args_list
                              if c[0][0] == "/game_event"
                              and c[0][1].get("event") == "LIGHTING"]
            self.assertTrue(len(lighting_calls) >= 1)
            last_lighting = lighting_calls[-1][0][1]
            self.assertEqual(last_lighting["data"]["value"], 1)

            # _redeploy_engine_active_configs is NOT called when waking with
            # a user RGB color — it's only called when RGB is disabled/black.
            mock_redeploy.assert_not_called()

    def test_afk_heartbeat_only_from_lighting_worker(self):
        def afk_heartbeats(mock_send):
            return [c for c in mock_send.call_args_list
                    if c[0][0] == "/game_heartbeat" and c[0][1].get("game") == "STEELSERIES_AFK_RGB"]

        self.api._AFK_HEARTBEAT_INTERVAL = 0.15
        self.api.set_rgb_color((0, 0, 0), enabled=False)  # wake = release to GG configs
        with patch.object(self.api, "send_data", return_value=True) as mock_send, \
             patch.object(self.api, "_redeploy_engine_active_configs"), \
             patch.object(self.api, "_stop_conflicting_gg_apps", return_value=False):
            self.api.set_lighting(False)  # AFK blackout: AFK_GAME drives the lighting
            self._wait_applied(("black",))

            # The render thread's heartbeat never touches AFK_GAME (it could land
            # right after a wake's /stop_game and revive it -> orange mouse).
            self.api.heartbeat()
            self.assertEqual(afk_heartbeats(mock_send), [])
            self.assertTrue(any(c[0] == ("/game_heartbeat", {"game": "STEELSERIES_OLED_HUB"})
                                for c in mock_send.call_args_list))

            # The Lighting-Worker keeps AFK_GAME alive while it owns the lighting.
            time.sleep(0.5)
            self.assertGreaterEqual(len(afk_heartbeats(mock_send)), 2)

            # After the wake release no AFK_GAME heartbeat follows the /stop_game.
            self.api.set_lighting(True)
            self._wait_applied(("released",))
            calls = mock_send.call_args_list
            last_stop = max(i for i, c in enumerate(calls)
                            if c[0][0] == "/stop_game" and c[0][1].get("game") == "STEELSERIES_AFK_RGB")
            time.sleep(0.5)
            after_stop = [c for i, c in enumerate(mock_send.call_args_list)
                          if i > last_stop and c[0][0] == "/game_heartbeat"
                          and c[0][1].get("game") == "STEELSERIES_AFK_RGB"]
            self.assertEqual(after_stop, [])

    def _lighting_calls(self, mock_send, endpoint):
        return [c[0][1] for c in mock_send.call_args_list if c[0][0] == endpoint]

    def test_afk_only_mouse_keeps_keyboard_on_gg(self):
        self.api.set_rgb_color((0, 0, 0), enabled=False)   # no user colour: GG lighting
        self.api.set_afk_devices(keyboard=False, mouse=True)
        with patch.object(self.api, "send_data", return_value=True) as mock_send, \
             patch.object(self.api, "_redeploy_engine_active_configs"):
            self.api.set_lighting(False)
            self._wait_applied(("zones", None, (0, 0, 0)))
            binds = self._lighting_calls(mock_send, "/bind_game_event")
            types = {h["device-type"] for h in binds[-1]["handlers"]}
            self.assertNotIn("rgb-per-key-zones", types)   # keyboard left to GG
            self.assertIn("rgb-10-zone", types)
            self.assertTrue(all(h["color"] == {"red": 0, "green": 0, "blue": 0} for h in binds[-1]["handlers"]))

    def test_afk_only_keyboard_keeps_mouse_colour(self):
        self.api.set_afk_devices(keyboard=True, mouse=False)  # user colour stays red on the mouse
        with patch.object(self.api, "send_data", return_value=True) as mock_send, \
             patch.object(self.api, "_redeploy_engine_active_configs"):
            self.api.set_lighting(False)
            self._wait_applied(("zones", (0, 0, 0), (255, 0, 0)))
            handlers = self._lighting_calls(mock_send, "/bind_game_event")[-1]["handlers"]
            self.assertIn("rgb-per-key-zones", {h["device-type"] for h in handlers})
            mouse = [h for h in handlers if h["device-type"] == "mouse"]
            self.assertTrue(all(h["color"] == {"red": 255, "green": 0, "blue": 0} for h in mouse))
            event = [e for e in self._lighting_calls(mock_send, "/game_event") if e.get("event") == "LIGHTING"][-1]
            self.assertEqual(event["data"]["frame"]["bitmap"][0], [0, 0, 0])  # keyboard black

    def test_afk_with_no_devices_selected_changes_nothing(self):
        self.api.set_rgb_color((0, 0, 0), enabled=False)
        self.api.set_afk_devices(keyboard=False, mouse=False)
        with patch.object(self.api, "send_data", return_value=True), \
             patch.object(self.api, "_redeploy_engine_active_configs"):
            self.api.set_lighting(False)
            self._wait_applied(("released",))

    def test_night_mode_turns_everything_off_and_back(self):
        self.api.set_rgb_color((0, 0, 0), enabled=False)
        self.api.set_afk_devices(keyboard=False, mouse=True)   # night mode ignores the AFK selection
        with patch.object(self.api, "send_data", return_value=True) as mock_send, \
             patch.object(self.api, "_redeploy_engine_active_configs"):
            self.api.set_night_mode(True)
            self._wait_applied(("black",))
            sent = mock_send.call_count
            self.api.set_night_mode(True)          # repeated calls send nothing
            time.sleep(0.2)
            self.assertEqual(mock_send.call_count, sent)
            self.api.set_night_mode(False)
            self._wait_applied(("released",))

    def test_bind_lighting_event_handlers(self):
        with patch.object(self.api, "send_data", return_value=True) as mock_send:
            self.api._bind_lighting_event()
            # Find call to /bind_game_event
            bind_calls = [c for c in mock_send.call_args_list if c[0][0] == "/bind_game_event"]
            self.assertEqual(len(bind_calls), 1)
            payload = bind_calls[0][0][1]
            handlers = payload["handlers"]

            # Apex 7 per-key bitmap check
            per_key = [h for h in handlers if h.get("device-type") == "rgb-per-key-zones"]
            self.assertEqual(len(per_key), 1)
            self.assertEqual(per_key[0]["mode"], "bitmap")
            self.assertEqual(per_key[0]["zone"], "all")

            # Mouse standard zones (wheel, logo - never zone: 'all')
            mouse_handlers = [h for h in handlers if h.get("device-type") == "mouse"]
            mouse_zones = {h["zone"] for h in mouse_handlers}
            self.assertEqual(mouse_zones, {"wheel", "logo"})
            for mh in mouse_handlers:
                self.assertEqual(mh["color"], {"red": 0, "green": 0, "blue": 0})

            # Multi-zone 10-zone (Rival 5)
            ten_zone = [h for h in handlers if h.get("device-type") == "rgb-10-zone"]
            self.assertEqual(len(ten_zone), 10)
            self.assertIn("one", {h["zone"] for h in ten_zone})
            self.assertIn("ten", {h["zone"] for h in ten_zone})

            # Check that /stop_game was called to deactivate immediately
            stop_calls = [c for c in mock_send.call_args_list if c[0][0] == "/stop_game"]
            self.assertTrue(len(stop_calls) >= 1)


if __name__ == "__main__":
    unittest.main()

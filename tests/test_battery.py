import unittest

from src.BatteryOverlay import BatteryOverlay, LowBatteryWatcher
from src.Config import Config
from src.HIDListener import parse_steelseries_battery, pid_from_path
from src.Timer import Timer


def raw(hex_bytes):
    return bytes.fromhex(hex_bytes)


class TestSteelSeriesBatteryReport(unittest.TestCase):
    # Real reports logged from an Arctis Nova 7 Gen 2
    def test_logged_reports(self):
        self.assertEqual(parse_steelseries_battery(raw("00 b0 02 64 00 64 64 00")), ("offline", None, False))
        self.assertEqual(parse_steelseries_battery(raw("00 b0 03 64 03 64 48 00")), ("battery", 100, False))
        self.assertEqual(parse_steelseries_battery(raw("00 b0 03 51 03 0c 64 00")), ("battery", 81, False))

    def test_charging_status_byte(self):
        # HeadsetControl: status 0x01 / 0x02 = charging (byte 4 here, after the report ID)
        self.assertEqual(parse_steelseries_battery(raw("00 b0 03 50 01 64 64 00")), ("battery", 80, True))
        self.assertEqual(parse_steelseries_battery(raw("00 b0 03 50 02 64 64 00")), ("battery", 80, True))
        # Charging over the cable while the headset itself is off still reports the level
        self.assertEqual(parse_steelseries_battery(raw("00 b0 02 32 01 00 00 00")), ("battery", 50, True))

    def test_discrete_models_and_other_reports(self):
        self.assertEqual(parse_steelseries_battery(raw("00 b0 03 03 03"), pid=0x2202), ("battery", 75, False))
        self.assertEqual(parse_steelseries_battery(raw("00 b0 03 03 03"), pid=0x227E), ("battery", 3, False))
        self.assertIsNone(parse_steelseries_battery(raw("00 b0 03 c8 03")))  # out of range
        self.assertIsNone(parse_steelseries_battery(raw("0c 02 03 01 00 06 33")))  # not a 0xB0 report
        self.assertIsNone(parse_steelseries_battery(raw("00 b0")))

    def test_user_headset_pid_is_nova7(self):
        # The tested Arctis Nova 7 enumerates as PID 0x22A1 (percentage firmware)
        self.assertEqual(parse_steelseries_battery(raw("00 b0 03 61 01 0d 64 00"), pid=0x22A1), ("battery", 97, True))
        self.assertEqual(parse_steelseries_battery(raw("00 b0 03 03 03"), pid=0x22A1), ("battery", 3, False))

    def test_nova5_layout(self):
        # HeadsetControl Nova 5: offline data[1]==0x02, level data[3], charging data[4]==0x01 (+1 here)
        self.assertEqual(parse_steelseries_battery(raw("00 b0 03 00 4b 00 00"), pid=0x2232), ("battery", 75, False))
        self.assertEqual(parse_steelseries_battery(raw("00 b0 03 00 4b 01 00"), pid=0x2253), ("battery", 75, True))
        self.assertEqual(parse_steelseries_battery(raw("00 b0 02 00 00 00 00"), pid=0x2232), ("offline", None, False))

    def test_arctis7plus_layout(self):
        # HeadsetControl Arctis 7+: offline data[1]==0x01, level data[2] 0-4, charging data[3]==0x01 (+1 here)
        self.assertEqual(parse_steelseries_battery(raw("00 b0 03 03 00"), pid=0x220E), ("battery", 75, False))
        self.assertEqual(parse_steelseries_battery(raw("00 b0 03 04 01"), pid=0x2236), ("battery", 100, True))
        self.assertEqual(parse_steelseries_battery(raw("00 b0 01 00 00"), pid=0x2212), ("offline", None, False))

    def test_unknown_headset_is_not_guessed(self):
        self.assertEqual(parse_steelseries_battery(raw("00 b0 03 51 03"), pid=0x1260), ("unsupported", None, False))  # Arctis 7 (other protocol)
        self.assertEqual(parse_steelseries_battery(raw("00 b0 03 51 03"), pid=0x22FF), ("unsupported", None, False))

    def test_pid_from_path(self):
        self.assertEqual(pid_from_path(r"\\?\hid#vid_1038&pid_227e&mi_03#7&abc"), 0x227E)
        self.assertIsNone(pid_from_path("no product id here"))
        self.assertIsNone(pid_from_path(None))


class TestLowBatteryWatcher(unittest.TestCase):
    def test_warns_once_per_threshold_with_hysteresis(self):
        w = LowBatteryWatcher()
        self.assertIsNone(w.update(40))
        self.assertEqual(w.update(15), 15)
        self.assertIsNone(w.update(14))
        self.assertIsNone(w.update(16))   # hovering around 15 does not repeat
        self.assertIsNone(w.update(15))
        self.assertEqual(w.update(5), 5)
        self.assertIsNone(w.update(4))
        self.assertIsNone(w.update(None))  # headset off keeps the state
        self.assertIsNone(w.update(4))

    def test_rearm_on_charge_or_recovery(self):
        w = LowBatteryWatcher()
        self.assertEqual(w.update(12), 15)
        self.assertIsNone(w.update(12, charging=True))
        self.assertEqual(w.update(12), 15)    # unplugged again while still low
        self.assertIsNone(w.update(25))
        self.assertEqual(w.update(3), 5)      # a big drop warns once, at the lowest threshold


class TestBatteryDrawing(unittest.TestCase):
    def setUp(self):
        self.config = Config({"width": 128, "height": 40})

    def _battery_column(self, pct, charging):
        timer = Timer(config=self.config, date_format=24, display_seconds=False,
                      use_polish_days=False, style=Timer.Style.STANDARD, language="EN")
        timer.show_battery = True
        timer.battery_getter = lambda: pct
        timer.battery_charging_getter = lambda: charging
        img = timer.get_image()
        return [[img.getpixel((x, y)) for x in range(115, 124)] for y in range(4, 21)]

    def test_charging_bolt_changes_the_icon(self):
        for pct in (10, 60, 100):
            self.assertNotEqual(self._battery_column(pct, False), self._battery_column(pct, True), pct)

    def test_overlay_renders(self):
        overlay = BatteryOverlay(self.config, timeout=1.0)
        self.assertFalse(overlay.should_display())
        overlay.trigger(14)
        self.assertTrue(overlay.should_display())
        img = overlay.get_image()
        self.assertEqual(img.size, (128, 40))
        self.assertTrue(any(img.getpixel((x, y)) for x in range(128) for y in range(40)))


if __name__ == "__main__":
    unittest.main()

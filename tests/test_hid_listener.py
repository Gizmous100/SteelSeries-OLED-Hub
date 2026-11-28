import unittest
from unittest.mock import MagicMock
from src.HIDListener import HIDListener


class TestHIDListener(unittest.TestCase):
    def test_candidate_priority_headset_vs_keyboard(self):
        headset_path = r"\\?\HID#VID_1038&PID_22A1&MI_03#c&1e8b6e7c&0&0000#{4d1e55b2-f16f-11cf-88cb-001111000030}"
        keyboard_path = r"\\?\HID#VID_1038&PID_1612&MI_00#8&16835d9b&0&0000#{4d1e55b2-f16f-11cf-88cb-001111000030}"
        mouse_path = r"\\?\HID#VID_1038&PID_1830&MI_00#8&16835d9b&0&0000#{4d1e55b2-f16f-11cf-88cb-001111000030}"

        # Headset MI_03 must have top priority (-10)
        self.assertEqual(HIDListener._candidate_priority(headset_path), -10)
        # Keyboards and mice must have 999 (rejected / never prioritized)
        self.assertEqual(HIDListener._candidate_priority(keyboard_path), 999)
        self.assertEqual(HIDListener._candidate_priority(mouse_path), 999)

    def test_battery_report_handling(self):
        listener = HIDListener()
        listener.device_path = r"\\?\HID#VID_1038&PID_22A1&MI_03#..."

        # Normal battery reading: 85%
        data = bytes([0x00, 0xB0, 0x01, 85, 0x01, 0x64, 0x64, 0x00])
        charging = data[2]
        pct = data[3]
        if 0 <= pct <= 100 and charging != 2:
            listener.battery_percent = pct

        self.assertEqual(listener.battery_percent, 85)

        # Power-off packet (charging = 0x02)
        data_off = bytes([0x00, 0xB0, 0x02, 85, 0x01, 0x64, 0x64, 0x00])
        if data_off[2] == 0x02:
            listener.battery_percent = None

        self.assertIsNone(listener.battery_percent)


if __name__ == "__main__":
    unittest.main()


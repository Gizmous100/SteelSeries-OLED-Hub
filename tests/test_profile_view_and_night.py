import unittest
from unittest.mock import MagicMock

from src.DisplayManager import DisplayManager


class TestNightWindow(unittest.TestCase):
    def test_window_across_midnight(self):
        f = DisplayManager.night_window_active
        self.assertTrue(f("23:00", "07:00", 23 * 60))
        self.assertTrue(f("23:00", "07:00", 2 * 60 + 30))
        self.assertFalse(f("23:00", "07:00", 7 * 60))       # end is exclusive
        self.assertFalse(f("23:00", "07:00", 12 * 60))

    def test_window_same_day_and_bad_input(self):
        f = DisplayManager.night_window_active
        self.assertTrue(f("13:00", "14:30", 14 * 60))
        self.assertFalse(f("13:00", "14:30", 15 * 60))
        self.assertFalse(f("08:00", "08:00", 8 * 60))       # empty window
        self.assertTrue(f("garbage", None, 23 * 60 + 30))   # falls back to 23:00-07:00
        self.assertTrue(f("22.15", "6:5", 22 * 60 + 20))    # dot separator, single-digit minutes


class TestProfileView(unittest.TestCase):
    def setUp(self):
        dm = DisplayManager.__new__(DisplayManager)
        dm.user_preferences = MagicMock()
        self.views = {"World of Warcraft": "stats", "Desktop": "bogus"}
        dm.user_preferences.get_preference.side_effect = lambda k, d=None: (
            self.views if k == "profile_oled_views" else d)
        self.dm = dm

    def test_view_for_active_profile(self):
        self.dm._active_profile_name = "World of Warcraft"
        self.assertEqual(self.dm._profile_oled_view(), "stats")
        self.assertTrue(self.dm._profile_views_active())

    def test_unknown_or_missing_views_use_default_rules(self):
        self.dm._active_profile_name = "Desktop"           # invalid value
        self.assertIsNone(self.dm._profile_oled_view())
        self.dm._active_profile_name = "Battlefield 6"     # no entry
        self.assertIsNone(self.dm._profile_oled_view())
        self.dm._active_profile_name = None
        self.assertIsNone(self.dm._profile_oled_view())
        self.views = {"Desktop": "bogus"}
        self.assertFalse(self.dm._profile_views_active())


if __name__ == "__main__":
    unittest.main()

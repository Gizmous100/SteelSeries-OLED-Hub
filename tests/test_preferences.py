import unittest
from unittest.mock import patch, mock_open
import json
from src.Config import Config
from src.UserPreferences import UserPreferences


class TestUserPreferences(unittest.TestCase):
    def test_config_dictionary_access(self):
        cfg = Config({"width": 128, "height": 40, "pause_steps": 15})
        self.assertEqual(cfg.width, 128)
        self.assertEqual(cfg.height, 40)
        self.assertEqual(cfg.pause_steps, 15)
        # Defaults populated
        self.assertEqual(cfg.scrollbar_padding, 2)
        self.assertEqual(cfg.primary, 1)

    def test_default_preferences_schema(self):
        prefs = UserPreferences()
        self.assertIn("afk_enabled", prefs.DEFAULT)
        self.assertIn("afk_timeout_minutes", prefs.DEFAULT)
        self.assertIn("afk_disable_in_games", prefs.DEFAULT)
        self.assertIn("weather_enabled", prefs.DEFAULT)
        self.assertIn("oled_language", prefs.DEFAULT)

    @patch("os.path.exists", return_value=True)
    def test_load_preferences_populates_missing_keys(self, mock_exists):
        stored = {"afk_enabled": False}
        with patch("builtins.open", mock_open(read_data=json.dumps(stored))):
            prefs = UserPreferences()
            prefs.load_preferences()
            self.assertFalse(prefs.get_preference("afk_enabled"))
            # Missing key should be filled from DEFAULT
            self.assertEqual(prefs.get_preference("afk_timeout_minutes"), prefs.DEFAULT["afk_timeout_minutes"])


if __name__ == "__main__":
    unittest.main()

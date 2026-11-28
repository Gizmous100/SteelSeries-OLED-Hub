import unittest

from src.gg_profiles import normalize_rgb, parse_profile_names


LOADOUTS = {"loadouts": [
    {"name": "Battlefield 6", "configs": [{"config_id": "bf-kb"}, {"config_id": "bf-mouse"}]},
    {"name": "Desktop", "configs": [{"config_id": "desk-kb"}, {"config_id": "desk-mouse"}]},
    {"name": "World of Warcraft", "configs": [{"config_id": "wow-kb"}]},
    {"name": "League of Legends", "configs": [{"config_id": "desk-kb"}]},  # shares a Desktop config
    {"name": "Desktop", "configs": []},  # duplicate name is listed once
]}

DEVICES = {"devices": [
    {"name": "apex_7", "configuration_metadata": [
        {"id": "desk-kb", "name": "Desktop"},
        {"id": "wow-kb", "name": "World of Warcraft"},
        {"id": "cfg-3", "name": "Config 3"},   # onboard profile in no loadout
        {"id": "cfg-4", "name": "Config 4"},
    ]},
    {"name": "rival_5", "configuration_metadata": [
        {"id": "mouse-only", "name": "Mouse Only"},  # the monitor ignores mouse-level switches
    ]},
]}


class TestGGProfiles(unittest.TestCase):
    def test_parse_profile_names_matches_profile_monitor_keys(self):
        self.assertEqual(
            parse_profile_names(LOADOUTS, DEVICES),
            ["Desktop", "Battlefield 6", "World of Warcraft", "League of Legends", "Config 3", "Config 4"],
        )

    def test_parse_profile_names_without_devices_or_garbage(self):
        self.assertEqual(parse_profile_names(LOADOUTS), ["Desktop", "Battlefield 6", "World of Warcraft", "League of Legends"])
        self.assertEqual(parse_profile_names({"loadouts": [None, 3, {"configs": None}]}, {"devices": [None]}), [])
        self.assertEqual(parse_profile_names([{"name": "Solo"}]), ["Solo"])

    def test_normalize_rgb(self):
        self.assertEqual(normalize_rgb([300, -5, 12.7]), [255, 0, 12])
        self.assertEqual(normalize_rgb((1, 2, 3, 4)), [1, 2, 3])
        self.assertIsNone(normalize_rgb("red"))
        self.assertIsNone(normalize_rgb([1, 2]))
        self.assertIsNone(normalize_rgb(None))


if __name__ == "__main__":
    unittest.main()

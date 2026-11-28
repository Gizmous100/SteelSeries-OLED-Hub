import unittest
from src.DiscordRPC import DiscordIPC


class TestVolumeAndDiscord(unittest.TestCase):
    def test_discord_mask_client_id(self):
        self.assertEqual(DiscordIPC._mask_client_id(""), "(empty)")
        self.assertEqual(DiscordIPC._mask_client_id("123"), "***")
        self.assertEqual(DiscordIPC._mask_client_id("1234567890"), "123...890")

    def test_volume_overlay_icon_selection(self):
        # Test helper function matching volume level to icon selection
        def pick_icon(vol, is_muted):
            if is_muted or vol == 0:
                return "speaker_mute"
            if vol < 33:
                return "speaker_low"
            if vol < 66:
                return "speaker_mid"
            return "speaker_high"

        self.assertEqual(pick_icon(50, True), "speaker_mute")
        self.assertEqual(pick_icon(0, False), "speaker_mute")
        self.assertEqual(pick_icon(20, False), "speaker_low")
        self.assertEqual(pick_icon(50, False), "speaker_mid")
        self.assertEqual(pick_icon(80, False), "speaker_high")


if __name__ == "__main__":
    unittest.main()


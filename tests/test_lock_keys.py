import time
import unittest
from unittest.mock import MagicMock, patch
from PIL import Image

from src.Config import Config
from src.LockKeysOverlay import LockKeysOverlay
from src.Timer import Timer
from src.utils import get_keyboard_lock_states


class TestLockKeys(unittest.TestCase):
    def setUp(self):
        self.config = Config()
        self.config.width = 128
        self.config.height = 40
        self.config.primary = 1
        self.config.secondary = 0

    def test_get_keyboard_lock_states_mocked(self):
        with patch("ctypes.windll.user32.GetKeyState") as mock_get_key_state:
            # VK_CAPITAL = 0x14, VK_NUMLOCK = 0x90, VK_SCROLL = 0x91
            def side_effect(vk):
                if vk == 0x14:
                    return 1  # Caps ON
                elif vk == 0x90:
                    return 0  # Num OFF
                elif vk == 0x91:
                    return 1  # Scroll ON
                return 0

            mock_get_key_state.side_effect = side_effect
            states = get_keyboard_lock_states()
            self.assertEqual(states, (True, False, True))

    def test_get_keyboard_lock_states_exception(self):
        with patch("ctypes.windll.user32.GetKeyState", side_effect=RuntimeError("user32 error")):
            states = get_keyboard_lock_states()
            self.assertEqual(states, (False, False, False))

    def test_lock_keys_overlay_trigger_and_display(self):
        overlay = LockKeysOverlay(self.config, timeout=1.0)
        self.assertFalse(overlay.should_display())

        overlay.trigger("CAPS LOCK", True, caps=True, num=False, scroll=False)
        self.assertTrue(overlay.should_display())

        img = overlay.get_image()
        self.assertIsInstance(img, Image.Image)
        self.assertEqual(img.size, (128, 40))
        self.assertEqual(img.mode, "1")

        # Test timeout expiry
        overlay._last_change = time.time() - 2.0
        self.assertFalse(overlay.should_display())

    def test_lock_keys_overlay_off_state(self):
        overlay = LockKeysOverlay(self.config, timeout=1.5)
        overlay.trigger("NUM LOCK", False, caps=False, num=False, scroll=False)
        self.assertTrue(overlay.should_display())
        img = overlay.get_image()
        self.assertEqual(img.size, (128, 40))

    def test_timer_draw_lock_badges_all_styles(self):
        for style in [Timer.Style.STANDARD, Timer.Style.BIG, Timer.Style.DATE_FOCUSED, Timer.Style.ANALOG]:
            timer = Timer(self.config, date_format=24, display_seconds=True, style=style)
            timer.show_lock_keys_clock = True
            timer.lock_keys_getter = lambda: (True, True, False)  # Caps & Num ON

            img = timer.get_image()
            self.assertIsInstance(img, Image.Image)
            self.assertEqual(img.size, (128, 40))

    def test_timer_cache_invalidation_on_lock_change(self):
        timer = Timer(self.config, date_format=24, display_seconds=False, style=Timer.Style.STANDARD)
        timer.show_lock_keys_clock = True

        state = [True, False, False]
        timer.lock_keys_getter = lambda: tuple(state)

        img1 = timer.get_image()
        img2 = timer.get_image()
        # Same state should return cached image
        self.assertIs(img1, img2)

        # Change lock state
        state[0] = False
        img3 = timer.get_image()
        self.assertIsNot(img1, img3)

    def test_timer_lock_keys_disabled(self):
        timer = Timer(self.config, date_format=24, display_seconds=False, style=Timer.Style.STANDARD)
        timer.show_lock_keys_clock = False
        timer.lock_keys_getter = lambda: (True, True, True)

        self.assertIsNone(timer._lock_keys())


if __name__ == "__main__":
    unittest.main()


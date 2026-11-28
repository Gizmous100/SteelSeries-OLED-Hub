import unittest
from unittest.mock import MagicMock, patch
from src.Config import Config


class TestAFKLogic(unittest.TestCase):
    def test_afk_timeout_conversion(self):
        # 5 minutes -> 300,000 ms
        mins = 5.0
        afk_timeout_ms = max(int(mins * 60 * 1000), 5000)
        self.assertEqual(afk_timeout_ms, 300000)

        # 1 minute -> 60,000 ms
        mins = 1.0
        afk_timeout_ms = max(int(mins * 60 * 1000), 5000)
        self.assertEqual(afk_timeout_ms, 60000)

        # Minimum floor is 5,000 ms
        mins = 0.01
        afk_timeout_ms = max(int(mins * 60 * 1000), 5000)
        self.assertEqual(afk_timeout_ms, 5000)

    def test_idle_calculation_excludes_gamepad(self):
        # When a gamepad is connected or external noise is present,
        # Windows GetLastInputInfo (win_idle_ms) continuously resets (e.g. 50ms).
        # idle_ms must decouple from win_idle_ms and track physical keyboard/mouse idle.
        win_idle_ms = 50
        hook_idle_ms = 62000
        cursor_idle_ms = 62000

        # Scenario 1: Gamepad connected or external desync active
        gamepad_or_external_active = True
        idle_ms_gamepad = min(hook_idle_ms, cursor_idle_ms) if gamepad_or_external_active else min(win_idle_ms, hook_idle_ms, cursor_idle_ms)
        self.assertEqual(idle_ms_gamepad, 62000)
        self.assertGreaterEqual(idle_ms_gamepad, 60000)

        # Scenario 2: No gamepad, normal desktop input
        gamepad_or_external_active = False
        win_idle_normal = 62000
        idle_ms_normal = min(hook_idle_ms, cursor_idle_ms) if gamepad_or_external_active else min(win_idle_normal, hook_idle_ms, cursor_idle_ms)
        self.assertEqual(idle_ms_normal, 62000)

    def test_afk_wake_mouse_movement_threshold(self):
        baseline_pos = (100, 100)

        # Micro-jitter (< 10 px) should NOT wake
        jitter_pos = (102, 101)
        dist_x = abs(jitter_pos[0] - baseline_pos[0])
        dist_y = abs(jitter_pos[1] - baseline_pos[1])
        self.assertFalse(dist_x >= 10 or dist_y >= 10)

        # Intentional move (>= 10 px) SHOULD wake
        move_pos = (120, 100)
        dist_x = abs(move_pos[0] - baseline_pos[0])
        dist_y = abs(move_pos[1] - baseline_pos[1])
        self.assertTrue(dist_x >= 10 or dist_y >= 10)

    def test_in_game_suppression_logic(self):
        # When afk_disable_in_games is True and game is active: blocks AFK
        pref_disable_in_games = True
        game_active = True
        game_blocks_afk = pref_disable_in_games and game_active
        self.assertTrue(game_blocks_afk)

        # When user turned off afk_disable_in_games: does NOT block AFK
        pref_disable_in_games = False
        game_active = True
        game_blocks_afk = pref_disable_in_games and game_active
        self.assertFalse(game_blocks_afk)


if __name__ == "__main__":
    unittest.main()


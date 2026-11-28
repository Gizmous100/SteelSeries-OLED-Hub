import unittest
from PIL import Image
from src.Config import Config
from src.Timer import Timer


class TestTimer(unittest.TestCase):
    def setUp(self):
        self.config = Config({"width": 128, "height": 40})
        self.timer = Timer(
            config=self.config,
            date_format=24,
            display_seconds=True,
            use_polish_days=True,
            style=Timer.Style.STANDARD,
            language="PL"
        )

    def test_day_translations_presence(self):
        expected_langs = ["EN", "PL", "DE", "ES", "FR", "IT", "PT", "TR", "NL"]
        for lang in expected_langs:
            self.assertIn(lang, Timer.DAY_TRANSLATIONS)
            self.assertEqual(len(Timer.DAY_TRANSLATIONS[lang]), 7)

    def test_language_switching(self):
        self.timer.set_language("DE")
        self.assertEqual(self.timer.language, "DE")
        self.timer.set_language("PL")
        self.assertEqual(self.timer.language, "PL")
        self.timer.set_language("INVALID")
        self.assertEqual(self.timer.language, "EN")

    def test_time_formatting(self):
        self.timer.set_date_format(24)
        self.timer.set_display_seconds(True)
        time_text, date_text = self.timer.get_current_time()
        self.assertEqual(len(time_text.split(":")), 3)

        self.timer.set_display_seconds(False)
        time_text_no_sec, _ = self.timer.get_current_time()
        self.assertEqual(len(time_text_no_sec.split(":")), 2)

    def test_render_all_styles(self):
        styles = [
            Timer.Style.STANDARD,
            Timer.Style.BIG,
            Timer.Style.DATE_FOCUSED,
            Timer.Style.ANALOG
        ]
        for s in styles:
            self.timer.set_style(s)
            img = self.timer.get_image()
            self.assertIsInstance(img, Image.Image)
            self.assertEqual(img.size, (128, 40))
            self.assertEqual(img.mode, "1")


if __name__ == "__main__":
    unittest.main()

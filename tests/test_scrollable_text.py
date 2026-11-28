import unittest
from PIL import Image, ImageDraw, ImageFont
from src.Config import Config
from src.ScrollableText import ScrollableText


class TestScrollableText(unittest.TestCase):
    def setUp(self):
        self.config = Config({
            "width": 128,
            "height": 40,
            "text_padding_left": 30,
            "pause_steps": 10
        })
        self.font = ImageFont.load_default()
        self.img = Image.new("1", (128, 40), 0)
        self.draw = ImageDraw.Draw(self.img)

    def test_short_text_no_scrolling(self):
        st = ScrollableText(self.config, self.font, "Hi", pos_y=0)
        st.pre_calculate_scroll_metrics(self.draw)
        self.assertFalse(st.need_scrolling)
        self.assertFalse(st.will_it_change())

    def test_long_text_requires_scrolling(self):
        long_str = "This is a very long title that definitely exceeds the 128 pixel width of the display"
        st = ScrollableText(self.config, self.font, long_str, pos_y=0)
        st.pre_calculate_scroll_metrics(self.draw)
        self.assertTrue(st.need_scrolling)
        self.assertGreater(st.max_step, 0)

    def test_step_progression(self):
        st = ScrollableText(self.config, self.font, "Long song text scrolling test", pos_y=0)
        st.pre_calculate_scroll_metrics(self.draw)
        initial_step = st.intern_step
        st.increase_step()
        self.assertEqual(st.intern_step, initial_step + 1)


if __name__ == "__main__":
    unittest.main()


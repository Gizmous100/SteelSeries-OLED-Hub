import unittest
import os
from PIL import Image
from src.image_utils import convert_color, convert_to_bitmap, fetch_content_path


class TestImageUtils(unittest.TestCase):
    def test_convert_color(self):
        self.assertEqual(convert_color(0), 0)
        self.assertEqual(convert_color(1), 1)
        self.assertEqual(convert_color(255), 1)

    def test_convert_to_bitmap_size(self):
        # 128x40 image has 128*40 = 5120 pixels.
        # 5120 / 8 bits = 640 bytes.
        img = Image.new("1", (128, 40), 0)
        buf = convert_to_bitmap(img)
        self.assertEqual(len(buf), 640)
        self.assertEqual(buf, b"\x00" * 640)

    def test_convert_to_bitmap_white(self):
        img = Image.new("1", (128, 40), 1)
        buf = convert_to_bitmap(img)
        self.assertEqual(len(buf), 640)
        self.assertEqual(buf, b"\xff" * 640)

    def test_fetch_content_path(self):
        path = fetch_content_path("assets/icons/icon.ico")
        self.assertTrue(os.path.exists(path), f"Path should exist: {path}")


if __name__ == "__main__":
    unittest.main()


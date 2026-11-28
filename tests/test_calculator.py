import unittest
from PIL import Image
from src.Config import Config
from src.Calculator import Calculator, _safe_eval, _ParseError


class TestCalculator(unittest.TestCase):
    def setUp(self):
        self.config = Config({"width": 128, "height": 40})
        self.calc = Calculator(self.config)

    def test_safe_eval_basic_operations(self):
        self.assertEqual(_safe_eval("2+2"), 4)
        self.assertEqual(_safe_eval("10-3"), 7)
        self.assertEqual(_safe_eval("4*5"), 20)
        self.assertEqual(_safe_eval("20/4"), 5)

    def test_safe_eval_precedence_and_parens(self):
        self.assertEqual(_safe_eval("2+3*4"), 14)
        self.assertEqual(_safe_eval("(2+3)*4"), 20)
        self.assertEqual(_safe_eval("10/(2+3)"), 2)

    def test_safe_eval_division_by_zero(self):
        with self.assertRaises(ZeroDivisionError):
            _safe_eval("5/0")

    def test_safe_eval_syntax_error(self):
        with self.assertRaises(_ParseError):
            _safe_eval("2++")

    def test_calculator_key_input_flow(self):
        self.calc.key_input("1")
        self.calc.key_input("2")
        self.calc.key_input("+")
        self.calc.key_input("8")
        self.calc.key_input("enter")
        self.assertEqual(self.calc._current, "20")

    def test_calculator_backspace_and_clear(self):
        self.calc.key_input("1")
        self.calc.key_input("2")
        self.calc.key_input("3")
        self.calc.key_input("backspace")
        self.assertEqual(self.calc._current, "12")
        self.calc.key_input("delete")
        self.assertEqual(self.calc._current, "0")

    def test_calculator_render(self):
        img = self.calc.get_image()
        self.assertIsInstance(img, Image.Image)
        self.assertEqual(img.size, (128, 40))
        self.assertEqual(img.mode, "1")


if __name__ == "__main__":
    unittest.main()

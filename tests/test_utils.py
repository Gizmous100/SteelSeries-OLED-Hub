import unittest
from src.utils import normalize_text


class TestUtils(unittest.TestCase):
    def test_normalize_text_polish_diacritics(self):
        # Polish characters should be replaced with ASCII equivalents
        pl_text = "Zażółć gęślą jaźń ZAŻÓŁĆ GĘŚLĄ JAŹŃ"
        expected = "Zazolc gesla jazn ZAZOLC GESLA JAZN"
        self.assertEqual(normalize_text(pl_text), expected)

    def test_normalize_text_german_and_spanish(self):
        de_text = "Schöne Grüße ä ö ü ß"
        expected_de = "Schone Grusse a o u ss"
        self.assertEqual(normalize_text(de_text), expected_de)

        es_text = "Canción niño"
        expected_es = "Cancion nino"
        self.assertEqual(normalize_text(es_text), expected_es)

    def test_normalize_text_empty_and_none(self):
        self.assertEqual(normalize_text(""), "")
        self.assertEqual(normalize_text(None), "")


if __name__ == "__main__":
    unittest.main()

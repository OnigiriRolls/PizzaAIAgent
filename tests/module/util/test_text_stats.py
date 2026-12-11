import unittest
from src.module.util.text_stats import text_stats


class TestTextStats(unittest.TestCase):

    def test_text_stats(self):
        data = {"text": "Salut lume"}
        result = text_stats(data)
        expected = {"chars": 10, "words": 2, "longest_word": "Salut"}
        self.assertEqual(result, expected)


if __name__ == "__main__":
    unittest.main()

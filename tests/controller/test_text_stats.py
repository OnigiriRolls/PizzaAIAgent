import unittest
import json

from flask import Flask
from src.controller.text import TextController


class TestTextController(unittest.TestCase):

    def setUp(self):
        self.app = Flask(__name__)
        controller = TextController()
        controller.register(self.app)
        self.client = self.app.test_client()

    def test_text_stats_with_valid_request(self):
        response = self.client.post("/text/stats", json={"text": "Salut lume"})

        self.assertEqual(response.status_code, 200)
        parsed_response = json.loads(response.get_data(as_text=True))
        self.assertIsInstance(parsed_response, dict)
        self.assertEqual(
            parsed_response["data"], {"chars": 10, "words": 2, "longest_word": "Salut"}
        )

    def test_text_stats_empty_text(self):
        response = self.client.post("/text/stats", json={"text": ""})
        self.assertEqual(response.status_code, 400)

    def test_text_stats_whitespace_only(self):
        response = self.client.post("/text/stats", json={"text": "     "})
        self.assertEqual(response.status_code, 400)

    def test_text_stats_missing_text(self):
        response = self.client.post("/text/stats", json={})
        self.assertEqual(response.status_code, 400)

    def test_text_stats_with_diacritics(self):
        response = self.client.post("/text/stats", json={"text": "șșșșș îî"})

        self.assertEqual(response.status_code, 200)
        parsed_response = json.loads(response.get_data(as_text=True))
        self.assertEqual(
            parsed_response["data"], {"chars": 8, "words": 2, "longest_word": "șșșșș"}
        )


if __name__ == "__main__":
    unittest.main()

import unittest
from unittest.mock import patch

from pydantic import ValidationError
from pydantic_ai.exceptions import UnexpectedModelBehavior
from src.module.service.llm_service import ask
from src.module.dtos.llm_response import LlmResponse


class TestLlmService(unittest.TestCase):

    def test_valid_payload(self):
        payload = {
            "category": "BUG",
            "summary": "Login fails.",
            "confidence": 0.95,
        }
        result = LlmResponse.model_validate(payload)

        self.assertEqual(result.category, "BUG")
        self.assertEqual(result.summary, "Login fails.")
        self.assertEqual(result.confidence, 0.95)

    def test_missing_field(self):
        payload = {
            "category": "BUG",
            "summary": "Login fails.",
        }
        with self.assertRaises(ValidationError):
            LlmResponse.model_validate(payload)

    def test_invalid_category(self):
        payload = {
            "category": "INVALID",
            "summary": "Login fails.",
            "confidence": 0.95,
        }
        with self.assertRaises(ValidationError):
            LlmResponse.model_validate(payload)

    def test_invalid_category_shows_validation_errors(self):
        payload = {
            "category": "INVALID",
            "summary": "Login fails.",
            "confidence": 0.95,
        }
        try:
            LlmResponse.model_validate(payload)
        except ValidationError as e:
            print("\nPydantic validation errors:")
            print(e.errors())
            print(e)
            self.assertEqual(e.errors()[0]["loc"], ("category",))
        else:
            self.fail("Expected a Pydantic ValidationError")

    @patch("src.module.service.llm_service.agent.run_sync")
    def test_invalid_llm_output_is_handled(self, mock_run_sync):
        mock_run_sync.side_effect = UnexpectedModelBehavior(
            "Could not produce a valid response."
        )
        with self.assertRaisesRegex(
            ValueError, "The AI could not generate a valid response."
        ):
            ask("The application crashes.")


if __name__ == "__main__":
    unittest.main()

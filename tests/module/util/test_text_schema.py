import unittest
from jsonschema import ValidationError
from src.module.util.validator_with_defaults import validate
from src.controller.schema.text import schema


class TestTextSchema(unittest.TestCase):
    def test_validate_valid_data(self):
        data = {"text": "Salut lume"}
        try:
            validate(schema, data)
        except ValidationError:
            self.fail("validate raised ValidationError unexpectedly!")

    def test_validate_missing_text(self):
        data = {}
        with self.assertRaises(ValidationError):
            validate(schema, data)

    def test_validate_empty_text(self):
        data = {"text": ""}
        with self.assertRaises(ValidationError):
            validate(schema, data)

    def test_validate_whitespace_only(self):
        data = {"text": "    "}
        with self.assertRaises(ValidationError):
            validate(schema, data)

    def test_validate_text_with_diacritics(self):
        data = {"text": "șșșșș îî"}
        try:
            validate(schema, data)
        except ValidationError:
            self.fail("validate raised ValidationError unexpectedly!")


if __name__ == "__main__":
    unittest.main()

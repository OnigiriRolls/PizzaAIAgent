import unittest
from jsonschema import ValidationError
from src.module.util.validator_with_defaults import apply_defaults, validate

class TestSchemaFunctions(unittest.TestCase):

    def test_apply_defaults(self):
        schema = {
            "type": "object",
            "properties": {
                "name": {"type": "string"},
                "age": {"type": "number", "default": 25}
            },
        }
        data = {"name": "John"}
        apply_defaults(schema, data)
        self.assertEqual(data['age'], 25)

    def test_apply_defaults_with_nested_structure(self):
        schema = {
            "type": "object",
            "properties": {
                "person": {
                    "type": "object",
                    "properties": {
                        "name": {"type": "string"},
                        "age": {"type": "number", "default": 25}
                    },
                },
            },
        }
        data = {"person": {"name": "John"}}
        apply_defaults(schema, data)
        self.assertEqual(data['person']['age'], 25)

    def test_validate_valid_data(self):
        schema = {
            "type": "object",
            "properties": {
                "name": {"type": "string"},
                "age": {"type": "number"},
            },
            "required": ["name", "age"]
        }
        data = {"name": "John", "age": 30}
        try:
            validate(schema, data)  # Should not raise an exception
        except ValidationError:
            self.fail("validate raised ValidationError unexpectedly!")

    def test_validate_invalid_data(self):
        schema = {
            "type": "object",
            "properties": {
                "name": {"type": "string"},
                "age": {"type": "number"},
            },
            "required": ["name", "age"]
        }
        data = {"name": "John"}
        with self.assertRaises(ValidationError):
            validate(schema, data)

if __name__ == '__main__':
    unittest.main()

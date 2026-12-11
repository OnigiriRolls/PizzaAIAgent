import unittest
import json
from jsonschema import ValidationError
from src.controller.demo import DemoController
from unittest.mock import MagicMock

class TestDemoController(unittest.TestCase):
    def test_handle_request_throws_exception(self):
        controller = DemoController()
        mock_args = MagicMock()
        mock_args.to_dict.return_value = {'key': 'value'}  # Mocked data, adjust as needed

        # Check if calling handle_request with mock_args raises an exception
        with self.assertRaises(ValidationError):
            controller.handle_request(mock_args)

    def test_handle_request_defaults(self):
            controller = DemoController()
            mock_args = MagicMock()
            mock_args.to_dict.return_value = {'test_param_str': ''}  # Mocked data, adjust as needed

            response = controller.handle_request(mock_args)
            parsed_response = json.loads(response)
            self.assertIsInstance(parsed_response, dict)
            self.assertIsInstance(parsed_response['data']['test_param_str'], str)
            self.assertIsInstance(parsed_response['data']['test_param_int'], int)
            self.assertEqual(parsed_response['data']['test_param_int'], 21)
            # log(response)

if __name__ == '__main__':
    unittest.main()

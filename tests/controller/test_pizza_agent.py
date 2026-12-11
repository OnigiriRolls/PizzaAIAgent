import unittest
import json
from unittest.mock import MagicMock

from flask import Flask

from src.controller.pizza_agent import PizzaAgentController


class TestPizzaAgentController(unittest.TestCase):

    def setUp(self):
        self.app = Flask(__name__)
        self.graph_service = MagicMock()
        self.pending_action_service = MagicMock()
        controller = PizzaAgentController(
            pizza_graph_service=self.graph_service,
            pending_action_service=self.pending_action_service,
        )
        controller.register(self.app)
        self.client = self.app.test_client()

    def test_chat_rejects_input_without_message(self):
        response = self.client.post(
            "/pizza-agent/chat",
            json={"thread_id": "test-thread", "message": "      "},
            headers={"x-api-key": "test-api-key"},
        )

        self.assertEqual(response.status_code, 400)
        response_data = json.loads(response.data)
        self.assertEqual(response_data["message"], "Bad Request")
        self.graph_service.process_message.assert_not_called()


if __name__ == "__main__":
    unittest.main()

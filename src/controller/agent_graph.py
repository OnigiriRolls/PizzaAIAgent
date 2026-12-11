from flask import request
from jsonschema import ValidationError
from .base import BaseController
from .schema.agent_graph import schema
from src.config import API_KEY_TO_USER_ID
from src.module.dtos.response import DefaultResponse
from src.module.service.agent_graph_service import AgentGraphService
from src.module.util.validator_with_defaults import validate


class AuthenticationError(Exception):
    pass


class AgentGraphController(BaseController):

    def __init__(self, service: AgentGraphService):
        self.service = service

    def register(self, app, *args):

        @app.route("/agent-graph/chat", methods=["POST"])
        def agent_graph_chat():
            """swagger_from_file: docs/agent-graph.yml"""
            response = DefaultResponse()
            try:
                data = request.get_json(silent=True)
                result = self.handle_request(
                    data=data, api_key=request.headers.get("x-api-key")
                )
                return result, 200
            except ValidationError as e:
                return str(response.set("error", str(e))), 400
            except AuthenticationError as e:
                return str(response.set("error", str(e))), 401
            except PermissionError as e:
                return str(response.set("error", str(e))), 403
            except Exception as e:
                return str(response.set("error", str(e))), 500

    def handle_request(self, data, api_key):
        validate(data=data, schema_object=schema)
        user_id = API_KEY_TO_USER_ID.get(api_key)
        if user_id is None:
            raise AuthenticationError("Invalid or missing API key.")
        result = self.service.process_message(
            user_id=user_id, thread_id=data["thread_id"], message=data["message"]
        )
        return str(DefaultResponse().set("OK", result))

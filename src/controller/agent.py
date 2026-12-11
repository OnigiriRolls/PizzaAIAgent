from flask import request
from jsonschema import ValidationError
from .base import BaseController
from .schema.agent import schema
from src.config import API_KEY_TO_USER_ID
from src.module.dtos.response import DefaultResponse
from src.module.agent.asset_agent import create_agent
from src.module.agent.asset_deps import Deps
from src.module.util.validator_with_defaults import validate


class AgentController(BaseController):
    def __init__(self):
        self.agent = create_agent()

    def register(self, app, *args):

        @app.route("/agent/chat", methods=["POST"])
        def agent_chat():
            """
            swagger_from_file: docs/agent-chat.yml
            """
            response = DefaultResponse()
            try:
                data = request.get_json()
                api_key = request.headers.get("x-api-key")
                result = self.handle_request(data, api_key)
                return result, 200
            except ValidationError as e:
                return str(response.set("error", str(e))), 400
            except PermissionError as e:
                return str(response.set("error", str(e))), 401
            except Exception as e:
                return str(response.set("error", str(e))), 500

    def handle_request(self, data, api_key):
        validate(data=data, schema_object=schema)
        user_id = API_KEY_TO_USER_ID.get(api_key)
        if user_id is None:
            raise PermissionError("Invalid or missing API key.")
        deps = Deps(user_id=user_id)
        result = self.agent.run_sync(data["message"], deps=deps)
        return str(DefaultResponse().set("OK", {"answer": result.output}))

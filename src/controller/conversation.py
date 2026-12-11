from flask import request
from jsonschema import ValidationError
from .base import BaseController
from .schema.conversation import schema
from src.config import API_KEY_TO_USER_ID
from src.module.dtos.response import DefaultResponse
from src.module.service.conversation_service import process_message
from src.module.util.validator_with_defaults import validate


class ConversationController(BaseController):

    def register(self, app, *args):

        @app.route("/conversation/message", methods=["POST"])
        def conversation_message():
            """
            swagger_from_file: docs/conversation-message.yml
            """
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
        result = process_message(
            user_id=user_id, thread_id=data["thread_id"], message=data["message"]
        )
        return str(
            DefaultResponse().set(
                "OK",
                {
                    "thread_id": data["thread_id"],
                    "answer": result["result"],
                    "history": result["history"],
                },
            )
        )


class AuthenticationError(Exception):
    pass

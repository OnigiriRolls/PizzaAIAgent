from .base import BaseController
from src.module.dtos.response import DefaultResponse
from flask import request
from .schema.llm import schema
from src.module.util.validator_with_defaults import validate
from src.module.service.llm_service import ask


class LlmController(BaseController):
    def register(self, app, *args):

        @app.route("/llm/chat", methods=["POST"])
        def ask_post():
            """
            swagger_from_file: docs/llm-chat.yml
            """
            response = DefaultResponse()
            try:
                return self.handle_request(request.get_json()), 200
            except Exception as e:
                status_code = 500
                if type(e).__name__ == "ValidationError":
                    status_code = 400
                return str(response.set("error", str(e))), status_code

    def handle_request(self, data):
        validate(data=data, schema_object=schema)
        message = data["message"]
        answer = ask(message)
        return str(DefaultResponse().set("OK", {"answer": answer}))

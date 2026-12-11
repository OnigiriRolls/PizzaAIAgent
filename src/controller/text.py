from .base import BaseController
from src.module.dtos.response import DefaultResponse
from flask import request
from .schema.text import schema
from src.module.util.validator_with_defaults import validate
from src.module.util.text_stats import text_stats as get_text_stats


class TextController(BaseController):
    def register(self, app, *args):

        @app.route("/text/stats", methods=["POST"])
        def text_stats():
            """
            swagger_from_file: docs/text-stats.yml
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
        result = get_text_stats(data)
        return str(DefaultResponse().set("OK", result))

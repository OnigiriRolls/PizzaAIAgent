from .base import BaseController
from src.module.dtos.response import DefaultResponse
from flask import request
from .schema.demo import schema
from src.module.util.validator_with_defaults import validate

class DemoController(BaseController):
    def register(self, app, *args):
        
        @app.route("/demo", methods=['GET'])
        def demo():
            """
            swagger_from_file: docs/demo.yml
            """
            response = DefaultResponse()
            try:
                return self.handle_request(request.args), 200
            except Exception as e:
                status_code = 500
                if type(e).__name__ == "ValidationError":
                    status_code = 400
                return str(response.set('error', str(e))), status_code
            
        @app.route("/demo2", methods=['POST'])
        def demo_post():
            """
            swagger_from_file: docs/demo-post.yml
            """
            response = DefaultResponse()
            try:
                data = request.get_json()
                result = {"received": data}
                return str(DefaultResponse().set('OK', result)), 200
            except Exception as e:
                status_code = 500
                if type(e).__name__ == "ValidationError":
                    status_code = 400
                return str(response.set('error', str(e))), status_code

    def handle_request(self, args):
        """
        Handle the request separately for easier unit testing.
        """
        # Convert to dictionary
        data = args.to_dict()

        validate(data=data, schema_object=schema)
        return str(DefaultResponse().set('OK', data))

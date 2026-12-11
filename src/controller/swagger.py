from src.module.swagger.flask_swagger import swagger
from .base import BaseController
from flask import jsonify
import os

class SwaggerController(BaseController):
    def register(self, app, *args):

        app.config['JSON_AS_ASCII'] = False

        # overwrite after_request function to add swagger related headers
        @app.after_request
        def after_request(response):
            response.headers.add('Access-Control-Allow-Origin', '*')
            response.headers.add('Access-Control-Allow-Headers',
                                "X-Requested-With, Content-Type, Accept, Authorization, x-api-key")
            response.headers.add('Access-Control-Allow-Methods',
                                "GET, POST, PUT, DELETE, OPTIONS")
            response.headers.add('Content-Type',
                                "application/json")
            return response

        @app.route("/swagger.json", methods=['GET', 'OPTIONS'])
        def swagger_json():
            swag = swagger(app, from_file_keyword='swagger_from_file')
            swag['info']['version'] = "1.0.0"
            swag['info']['title'] = "rc-python-skeleton-app"
            swag['schemes'] =  ["http"] if os.getenv("DEVELOPMENT") else ["https"]
            return jsonify(swag)

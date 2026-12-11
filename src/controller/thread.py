from flask import request


from .base import BaseController
from src.module.dtos.response import DefaultResponse
from src.module.service.thread_service import ThreadService
from src.module.exceptions import AuthenticationError, ThreadNotFoundError
from src.config import API_KEY_TO_USER_ID


class ThreadController(BaseController):

    def __init__(self, thread_service: ThreadService):
        self.thread_service = thread_service

    def register(self, app, *args):
        @app.route("/threads", methods=["GET"])
        def get_threads():
            """swagger_from_file: docs/threads-list.yml"""
            response = DefaultResponse()
            try:
                user_id = self._get_user(request.headers.get("x-api-key"))
                threads = self.thread_service.get_user_threads(user_id)
                return str(response.set("OK", {"threads": threads})), 200
            except AuthenticationError as e:
                return str(response.set("error", str(e))), 401
            except Exception as e:
                return str(response.set("error", str(e))), 500

        @app.route("/threads/<string:thread_id>", methods=["DELETE"])
        def delete_thread(thread_id):
            """swagger_from_file: docs/threads-delete.yml"""
            response = DefaultResponse()
            try:
                user_id = self._get_user(request.headers.get("x-api-key"))
                result = self.thread_service.delete_thread(
                    thread_id=thread_id,
                    user_id=user_id,
                )
                return str(response.set("OK", result)), 200
            except AuthenticationError as e:
                return str(response.set("error", str(e))), 401
            except PermissionError as e:
                return str(response.set("error", str(e))), 403
            except ThreadNotFoundError as e:
                return str(response.set("Not Found", str(e))), 404
            except Exception as e:
                return str(response.set("error", str(e))), 500

    def _get_user(self, api_key):
        user_id = API_KEY_TO_USER_ID.get(api_key)
        if user_id is None:
            raise AuthenticationError("Invalid or missing API key.")
        return user_id

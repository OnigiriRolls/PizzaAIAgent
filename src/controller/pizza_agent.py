from flask import request
from jsonschema import ValidationError

from .base import BaseController
from src.module.exceptions import AuthenticationError
from src.module.dtos.response import DefaultResponse
from src.module.util.validator_with_defaults import validate
from src.module.service.pizza_graph_service import PizzaGraphService
from src.module.service.pending_action_service import PendingActionService
from src.controller.schema.pizza_agent import schema
from src.controller.schema.agent_confirm import schema as confirm_schema
from src.controller.schema.agent_native_confirm import schema as native_confirm_schema
from src.config import API_KEY_TO_USER_ID


class PizzaAgentController(BaseController):
    def __init__(
        self,
        pizza_graph_service: PizzaGraphService,
        pending_action_service: PendingActionService,
    ):
        self.pizza_graph_service = pizza_graph_service
        self.pending_action_service = pending_action_service

    def register(self, app, *args):
        @app.route("/pizza-agent/chat", methods=["POST"])
        def pizza_agent_chat():
            """swagger_from_file: docs/pizza-agent-chat.yml"""
            response = DefaultResponse()
            try:
                data = request.get_json()
                result = self.handle_request(
                    data=data, api_key=request.headers.get("x-api-key")
                )
                return result, 200
            except ValueError as e:
                return str(response.set("Bad Request", str(e))), 400
            except ValidationError as e:
                return str(response.set("Bad Request", str(e))), 400
            except AuthenticationError as e:
                return str(response.set("error", str(e))), 401
            except PermissionError as e:
                return str(response.set("error", str(e))), 403
            except Exception as e:
                return str(response.set("error", str(e))), 500

        @app.route("/pizza-agent/confirm", methods=["POST"])
        def confirm_order():
            """swagger_from_file: docs/agent-confirm.yml"""
            response = DefaultResponse()
            try:
                data = request.get_json()
                result = self.handle_confirmation(
                    data=data,
                    api_key=request.headers.get("x-api-key"),
                )
                return result, 200
            except ValueError as e:
                return str(response.set("Bad Request", str(e))), 400
            except ValidationError as e:
                return str(response.set("Bad Request", str(e))), 400
            except AuthenticationError as e:
                return str(response.set("error", str(e))), 401
            except PermissionError as e:
                return str(response.set("error", str(e))), 403
            except Exception as e:
                return str(response.set("error", str(e))), 500

        @app.route("/pizza-agent/native-confirm", methods=["POST"])
        def confirm_native_order():
            """swagger_from_file: docs/agent-native-confirm.yml"""
            response = DefaultResponse()
            try:
                data = request.get_json()
                result = self.handle_native_confirmation(
                    data=data,
                    api_key=request.headers.get("x-api-key"),
                )
                return result, 200
            except ValueError as e:
                return str(response.set("Bad Request", str(e))), 400
            except ValidationError as e:
                return str(response.set("Bad Request", str(e))), 400
            except AuthenticationError as e:
                return str(response.set("error", str(e))), 401
            except PermissionError as e:
                return str(response.set("error", str(e))), 403
            except Exception as e:
                return str(response.set("error", str(e))), 500

    def _get_user(self, api_key):
        user_id = API_KEY_TO_USER_ID.get(api_key)
        if user_id is None:
            raise AuthenticationError("Invalid or missing API key.")
        return user_id

    def handle_request(self, data, api_key):
        validate(data=data, schema_object=schema)
        user_id = self._get_user(api_key)
        thread_id = data["thread_id"]
        use_native_approval = data.get("use_native_approval", False)
        result = self.pizza_graph_service.process_message(
            user_id=user_id,
            thread_id=thread_id,
            message=data["message"],
            use_native_approval=use_native_approval,
        )

        if use_native_approval:
            pending_action = result.get("native_pending_action")
        else:
            pending_action = self.pending_action_service.process_order_update(
                thread_id=thread_id,
                user_id=user_id,
                order=result["order"] if result.get("order_updated") else None,
            )

        response_data = {
            "thread_id": thread_id,
            "answer": result["answer"],
            "order": result.get("order"),
            "pending_action": pending_action,
        }
        return str(DefaultResponse().set("OK", response_data))

    def handle_confirmation(self, data, api_key):
        validate(data=data, schema_object=confirm_schema)

        user_id = self._get_user(api_key)
        pending_id = data.get("pending_id")
        thread_id = data.get("thread_id")
        self.pending_action_service.validate_action_owner(
            pending_id=pending_id,
            thread_id=thread_id,
            user_id=user_id,
        )

        decision = data.get("decision")
        result = self.pending_action_service.process_confirmation(
            action_id=pending_id,
            decision=decision,
        )
        return str(DefaultResponse().set("OK", result))

    def handle_native_confirmation(self, data, api_key):
        validate(data=data, schema_object=native_confirm_schema)
        user_id = self._get_user(api_key)
        thread_id = data.get("thread_id")
        result = self.pizza_graph_service.process_native_confirmation(
            user_id=user_id,
            thread_id=thread_id,
            tool_call_id=data["tool_call_id"],
            decision=data["decision"],
        )
        return str(DefaultResponse().set("OK", result))

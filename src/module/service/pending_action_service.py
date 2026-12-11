from typing import Literal

from src.module.service.pizza_service import confirm_order
from src.module.model.pending_action import PendingAction


class PendingActionService:

    def __init__(self):
        self.pending_actions: dict[str, PendingAction] = {}

    def create_pending_action(
        self,
        thread_id: str,
        user_id: int,
        tool: str,
        args: dict,
        review: dict,
    ) -> PendingAction:
        action = PendingAction(
            thread_id=thread_id,
            user_id=user_id,
            tool=tool,
            args=args,
            review=review,
        )
        self.pending_actions[action.id] = action
        return action

    def get_pending_action(self, action_id: str) -> PendingAction:
        action = self.pending_actions.get(action_id)
        if action is None:
            raise ValueError("Pending action not found.")
        return action

    def update_status(
        self,
        action_id: str,
        status: Literal["approved", "rejected", "superseded"],
    ) -> PendingAction:
        action = self.get_pending_action(action_id)
        if action.status != "pending":
            raise ValueError(
                f"Action has already been processed. Status: {action.status}"
            )
        action.status = status
        return action

    def create_order_confirmation_proposal(
        self,
        thread_id: str,
        user_id: int,
        order: dict,
    ) -> PendingAction:
        if order.get("status") != "draft":
            raise ValueError("Only draft orders can be proposed for confirmation.")
        if not order.get("items"):
            raise ValueError("Cannot confirm an empty order.")

        review_items = []
        for item in order["items"]:
            quantity = item["quantity"]
            unit_price = item["unit_price"]
            review_items.append(
                {
                    "pizza_name": item["pizza_name"],
                    "quantity": quantity,
                    "unit_price": unit_price,
                    "subtotal": round(quantity * unit_price, 2),
                }
            )

        review = {
            "action": "Confirm order",
            "description": "Review and confirm your pizza order.",
            "items": review_items,
            "total_price": order["total_price"],
        }
        return self.create_pending_action(
            thread_id=thread_id,
            user_id=user_id,
            tool="confirm_order",
            args={
                "order": order,
            },
            review=review,
        )

    def supersede_pending_order_actions(
        self,
        thread_id: str,
        user_id: int,
    ):
        for action in self.pending_actions.values():
            if (
                action.thread_id == thread_id
                and action.user_id == user_id
                and action.tool == "confirm_order"
                and action.status == "pending"
            ):
                action.status = "superseded"

    def get_active_order_action(self, thread_id: str, user_id: int):
        for action in self.pending_actions.values():
            if (
                action.thread_id == thread_id
                and action.user_id == user_id
                and action.tool == "confirm_order"
                and action.status == "pending"
            ):
                return action
        return None

    def validate_action_owner(self, pending_id, thread_id, user_id):
        action = self.get_pending_action(pending_id)
        if action.thread_id != thread_id:
            raise PermissionError("This action belongs to another conversation.")
        if action.user_id != user_id:
            raise PermissionError("This action belongs to another user.")
        if action.status != "pending":
            raise ValueError(
                f"Action has already been processed. Status: {action.status}"
            )
        return action

    def process_order_update(
        self, thread_id: str, user_id: int, order: dict | None
    ) -> dict | None:
        if order is not None:
            self.supersede_pending_order_actions(thread_id, user_id)
            action = self.create_order_confirmation_proposal(
                thread_id=thread_id,
                user_id=user_id,
                order=order,
            )
        else:
            action = self.get_active_order_action(thread_id, user_id)
        return self._build_pending_action_response(action)

    def _build_pending_action_response(self, action):
        if action is None:
            return None
        return {
            "id": action.id,
            "status": action.status,
            "review": action.review,
        }

    def process_confirmation(self, action_id: str, decision: str):
        action = self.get_pending_action(action_id)
        
        if decision == "reject":
            self.update_status(action_id, "rejected")
            return {
                "pending_id": action_id,
                "status": "rejected",
                "message": "Order was rejected.",
            }

        if decision == "approve":
            order = confirm_order(action.args["order"]["items"])
            self.update_status(action_id, "approved")

            return {
                "pending_id": action_id,
                "status": "approved",
                "order": order,
                "message": "Order confirmed successfully.",
            }
        
        raise ValueError("Invalid decision.")

import unittest

from src.module.service.pizza_service import get_pizza_details
from src.module.service.pending_action_service import PendingActionService
from src.module.service.pizza_service import validate_and_build_order


class TestPendingActionService(unittest.TestCase):

    def test_unconfirmed_order_does_not_reduce_stock(self):
        service = PendingActionService()
        pizza = get_pizza_details(1)
        initial_stock = pizza["quantity"]
        order = validate_and_build_order([{"pizza_id": 1, "quantity": 2}])
        pending_action = service.create_order_confirmation_proposal(
            thread_id="test-thread",
            user_id=7,
            order=order,
        )
        self.assertEqual(pending_action.status, "pending")
        self.assertEqual(pizza["quantity"], initial_stock)
        self.assertEqual(pizza["quantity"], 15)


if __name__ == "__main__":
    unittest.main()

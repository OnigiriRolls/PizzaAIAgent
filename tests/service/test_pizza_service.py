import pytest

from src.module.service.pizza_service import (
    get_pizza_details,
    validate_and_build_order,
)


def test_validate_and_build_order_rejects_quantity_above_stock():
    pizza = get_pizza_details(1)
    initial_stock = pizza["quantity"]

    with pytest.raises(ValueError):
        validate_and_build_order([{"pizza_id": 1, "quantity": initial_stock + 1}])

    assert pizza["quantity"] == initial_stock

import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PROJECT_ROOT))

import json

from mcp.server.fastmcp import FastMCP
from src.module.service import pizza_service

mcp = FastMCP("PizzaServer")


@mcp.tool()
def add_numbers(a: int, b: int) -> int:
    """
    Add two numbers and return the result.
    """
    return a + b


@mcp.tool()
def get_available_pizzas():
    """Return all currently available pizzas with their details."""
    return pizza_service.get_menu()


@mcp.tool()
def get_pizza_details(pizza_id: int):
    """Return details for a pizza using its ID."""
    return pizza_service.get_pizza_details(pizza_id)


@mcp.tool()
def check_availability(pizza_id: int, requested_quantity: int = 1):
    """Check whether a pizza is available in the requested quantity."""
    return pizza_service.check_pizza_availability(pizza_id, requested_quantity)


@mcp.tool()
def calculate_total(items: list[dict]):
    """Calculate the total price of an order."""
    return pizza_service.calculate_order_total(items)


@mcp.resource("pizza://info")
def pizza_info() -> str:
    """Return information about the pizza restaurant."""
    return json.dumps(
        {
            "name": "Pizza Restaurant",
            "tools": [
                "add_numbers",
                "get_available_pizzas",
                "get_pizza_details_by_id",
                "check_availability",
                "calculate_total",
            ],
        },
        indent=2,
    )


if __name__ == "__main__":
    mcp.run(transport="stdio")

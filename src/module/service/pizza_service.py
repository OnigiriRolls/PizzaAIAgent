pizzas = [
    {
        "id": 1,
        "name": "Margherita",
        "category": "Vegetarian",
        "ingredients": ["tomato sauce", "mozzarella", "basil"],
        "price": 28.0,
        "quantity": 15,
    },
    {
        "id": 2,
        "name": "Pepperoni",
        "category": "Meat",
        "ingredients": ["tomato sauce", "mozzarella", "pepperoni"],
        "price": 34.0,
        "quantity": 10,
    },
    {
        "id": 3,
        "name": "Quattro Formaggi",
        "category": "Vegetarian",
        "ingredients": ["mozzarella", "gorgonzola", "parmesan", "cheddar"],
        "price": 38.0,
        "quantity": 6,
    },
    {
        "id": 4,
        "name": "Vegetarian",
        "category": "Vegetarian",
        "ingredients": ["tomato sauce", "mushrooms", "peppers", "olives"],
        "price": 32.0,
        "quantity": 12,
    },
    {
        "id": 5,
        "name": "Capricciosa",
        "category": "Meat",
        "ingredients": ["tomato sauce", "mozzarella", "ham", "mushrooms", "olives"],
        "price": 36.0,
        "quantity": 8,
    },
    {
        "id": 6,
        "name": "Diavola",
        "category": "Spicy",
        "ingredients": ["tomato sauce", "mozzarella", "spicy salami", "chili"],
        "price": 35.0,
        "quantity": 0,
    },
    {
        "id": 7,
        "name": "Prosciutto e Funghi",
        "category": "Meat",
        "ingredients": ["tomato sauce", "mozzarella", "ham", "mushrooms"],
        "price": 35.0,
        "quantity": 4,
    },
    {
        "id": 8,
        "name": "BBQ Chicken",
        "category": "Meat",
        "ingredients": ["BBQ sauce", "mozzarella", "chicken", "red onion"],
        "price": 39.0,
        "quantity": 7,
    },
]


def get_menu():
    return [pizza for pizza in pizzas if pizza["quantity"] > 0]


class PizzaNotFoundError(Exception):
    pass


def get_pizza_details(pizza_id: int):
    for pizza in pizzas:
        if pizza["id"] == pizza_id:
            return pizza
    raise PizzaNotFoundError(f"Pizza with ID {pizza_id} was not found.")


def check_pizza_availability(pizza_id: int, requested_quantity: int = 1) -> dict:
    pizza = get_pizza_details(pizza_id)
    if requested_quantity <= 0:
        return {"available": False, "message": "Quantity must be greater than zero."}

    available = pizza["quantity"] >= requested_quantity
    return {
        "available": available,
        "pizza_name": pizza["name"],
        "requested_quantity": requested_quantity,
        "stock_quantity": pizza["quantity"],
        "message": (
            "Sufficient stock available."
            if available
            else f"Only {pizza['quantity']} units are available."
        ),
    }


def calculate_order_total(items: list[dict]) -> float:
    total = 0.0
    for item in items:
        pizza = get_pizza_details(item["pizza_id"])
        quantity = item["quantity"]
        checkQuantityIsPositiveInteger(quantity)

        if pizza["quantity"] < quantity:
            raise ValueError(
                f"Only {pizza['quantity']} units of {pizza['name']} are available."
            )

        total += pizza["price"] * quantity
    return round(total, 2)


def validate_and_build_order(items: list[dict]) -> dict:
    if not items:
        raise ValueError("Order cannot be empty.")
    validated_items = []
    total_price = 0.0
    quantities = {}
    for item in items:
        pizza_id = item["pizza_id"]
        quantity = item["quantity"]
        checkQuantityIsPositiveInteger(quantity)
        quantities[pizza_id] = quantities.get(pizza_id, 0) + quantity

    for pizza_id, quantity in quantities.items():
        pizza = get_pizza_details(pizza_id)
        availability = check_pizza_availability(pizza_id, quantity)
        if not availability["available"]:
            raise ValueError(f"{pizza['name']}: {availability['message']}")

        subtotal = pizza["price"] * quantity
        total_price += subtotal
        validated_items.append(
            {
                "pizza_id": pizza["id"],
                "pizza_name": pizza["name"],
                "quantity": quantity,
                "unit_price": pizza["price"],
            }
        )

    return {
        "items": validated_items,
        "total_price": total_price,
        "status": "draft",
    }


def confirm_order(items):
    order = validate_and_build_order(items)
    print("\n========== STOCK BEFORE CONFIRMATION ==========")
    for item in order["items"]:
        pizza = get_pizza_details(item["pizza_id"])
        print(f"{pizza['name']}: " f"{pizza['quantity']} available")

    for item in order["items"]:
        pizza = get_pizza_details(item["pizza_id"])
        old_quantity = pizza["quantity"]
        pizza["quantity"] -= item["quantity"]
        print(
            f"[STOCK UPDATE] {pizza['name']}: "
            f"{old_quantity} -> {pizza['quantity']} "
            f"(-{item['quantity']})"
        )

    order["status"] = "confirmed"
    print("========== STOCK AFTER CONFIRMATION ==========\n")
    return order


def checkQuantityIsPositiveInteger(quantity):
    if not isinstance(quantity, int) or isinstance(quantity, bool) or quantity <= 0:
        raise ValueError("Quantity must be a positive integer.")
    return True

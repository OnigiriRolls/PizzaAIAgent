assets = [
    {
        "id": 1002,
        "name": "Monitor",
        "status": "Assigned",
        "user_id": 7,
    },
    {
        "id": 1003,
        "name": "Laptop",
        "status": "Assigned",
        "user_id": 7,
    },
    {
        "id": 1004,
        "name": "Keyboard",
        "status": "Available",
        "user_id": None,
    },
    {
        "id": 1005,
        "name": "Copilot License",
        "status": "Assigned",
        "user_id": 8,
    },
    {
        "id": 1006,
        "name": "JetBrains License",
        "status": "Assigned",
        "user_id": 8,
    },
]

users = [7, 8]


class ValidationError(Exception):
    pass


def list_user_assets(user_id: int) -> list[dict] | dict:
    """Return all assets assigned to a specific user."""
    if user_id not in users:
        raise ValidationError(f"User with ID {user_id} does not exist.")
    return [asset for asset in assets if asset["user_id"] == user_id]


def get_asset(asset_id: int) -> dict:
    """Return an asset by its ID"""
    for asset in assets:
        if asset["id"] == asset_id:
            return asset
    raise ValidationError(f"Asset with ID {asset_id} does not exist.")


def get_user_asset(user_id: int, asset_id: int) -> dict:
    """Return an asset if it belongs to the specified user."""
    if user_id not in users:
        raise ValidationError(f"User with ID {user_id} does not exist.")
    for asset in assets:
        if asset["id"] == asset_id and asset["user_id"] == user_id:
            return asset
    raise ValidationError(
        f"Asset with ID {asset_id} was not found for the current user."
    )

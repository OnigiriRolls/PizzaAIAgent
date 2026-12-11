from src.module.service.asset_service import (
    ValidationError,
    list_user_assets,
    get_user_asset,
)


def test_list_user_assets_returns_only_assets_of_requested_user():
    result = list_user_assets(7)
    assert len(result) == 2
    assert all(asset["user_id"] == 7 for asset in result)


def test_list_user_assets_raises_error_for_unknown_user():
    try:
        list_user_assets(999)
        assert False, "Expected ValidationError"
    except ValidationError:
        pass


def test_get_user_asset_returns_asset_owned_by_user():
    result = get_user_asset(user_id=7, asset_id=1002)
    assert result["id"] == 1002
    assert result["name"] == "Monitor"
    assert result["user_id"] == 7


def test_get_user_asset_rejects_asset_owned_by_another_user():
    try:
        get_user_asset(user_id=8, asset_id=1002)
        assert False, "Expected ValidationError"
    except ValidationError:
        pass


def test_get_user_asset_rejects_nonexistent_asset():
    try:
        get_user_asset(user_id=7, asset_id=9999)
        assert False, "Expected ValidationError"
    except ValidationError:
        pass

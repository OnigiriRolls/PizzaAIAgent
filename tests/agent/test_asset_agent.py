from unittest.mock import patch
from pydantic_ai.models.test import TestModel
from src.module.agent.asset_agent import create_agent
from src.module.agent.asset_deps import Deps


def test_agent_calls_list_user_assets_with_authenticated_user():
    test_model = TestModel(call_tools=["list_user_assets"])
    agent = create_agent(model=test_model)

    with patch(
        "src.module.agent.asset_agent.find_user_assets"
    ) as mock_find_user_assets:

        mock_find_user_assets.return_value = [
            {
                "id": 1005,
                "name": "Copilot License",
                "status": "Assigned",
                "user_id": 8,
            }
        ]
        result = agent.run_sync(
            "What assets are assigned to me?",
            deps=Deps(user_id=8),
        )
        mock_find_user_assets.assert_called_once_with(8)
        assert result.output is not None

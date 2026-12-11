from pydantic_ai import Agent, ModelMessagesTypeAdapter
from src.module.graphs.agent_state import AgentState
from langchain_core.runnables import RunnableConfig
from src.module.agent.asset_agent import create_agent
from src.module.agent.asset_deps import Deps


def prepare_message(state: AgentState) -> dict:
    message = state.get("message", "")
    if not isinstance(message, str) or not message.strip():
        return {"route": "invalid"}
    return {"message": message.strip(), "route": "agent"}


def call_agent(agent: Agent):
    def node(state: AgentState, config: RunnableConfig) -> dict:
        user_id = config["configurable"]["user_id"]
        history = ModelMessagesTypeAdapter.validate_python(state.get("history", []))
        result = agent.run_sync(
            state["message"], message_history=history, deps=Deps(user_id=user_id)
        )
        return {
            "answer": result.output,
            "history": ModelMessagesTypeAdapter.dump_python(
                result.all_messages(), mode="json"
            ),
        }

    return node


def handle_invalid_message(state: AgentState) -> dict:
    return {"answer": "Please provide a valid message."}


def format_response(state: AgentState) -> dict:
    answer = state.get("answer", "")
    return {"answer": str(answer).strip()}

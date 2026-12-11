from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.memory import InMemorySaver
from pydantic_ai import Agent
from src.module.graphs.agent_state import AgentState
from src.module.graphs.nodes.agent_nodes import (
    prepare_message,
    call_agent,
    handle_invalid_message,
    format_response,
)


def route_message(state: AgentState) -> str:
    return state["route"]


def create_graph(agent: Agent):
    graph = StateGraph(AgentState)

    graph.add_node("prepare_message", prepare_message)
    graph.add_node("call_agent", call_agent(agent))
    graph.add_node("handle_invalid_message", handle_invalid_message)
    graph.add_node("format_response", format_response)

    graph.add_edge(START, "prepare_message")

    graph.add_conditional_edges(
        "prepare_message",
        route_message,
        {"agent": "call_agent", "invalid": "handle_invalid_message"},
    )

    graph.add_edge("call_agent", "format_response")
    graph.add_edge("handle_invalid_message", "format_response")
    graph.add_edge("format_response", END)

    return graph.compile(checkpointer=InMemorySaver())

from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.checkpoint.sqlite import SqliteSaver
from src.module.graphs.agent_state import AgentState
from src.module.graphs.nodes.pizza_nodes import (
    call_order_agent_native,
    classify_request_jev,
    prepare_message,
    classify_request,
    call_menu_agent,
    call_order_agent,
    call_calculator_agent,
    handle_other,
    format_response,
)


def route_request(state: AgentState) -> str:
    route = state["route"]
    if route == "order" and state.get("use_native_approval", False):
        return "order_native"
    return route


def create_graph(
    classifier_agent,
    menu_agent,
    order_agent,
    calculator_agent,
    native_order_agent,
    jev_service,
    checkpointer,
):
    graph = StateGraph(AgentState)
    graph.add_node("prepare_message", prepare_message)
    graph.add_node("classify_request", classify_request(classifier_agent))
    # graph.add_node("classify_request", classify_request_jev(jev_service))
    graph.add_node("call_menu_agent", call_menu_agent(menu_agent))
    graph.add_node("call_order_agent", call_order_agent(order_agent))
    graph.add_node(
        "call_order_agent_native",
        call_order_agent_native(native_order_agent),
    )
    graph.add_node(
        "call_calculator_agent",
        call_calculator_agent(calculator_agent),
    )
    graph.add_node("handle_other", handle_other)
    graph.add_node("format_response", format_response)

    graph.add_edge(START, "prepare_message")
    graph.add_edge("prepare_message", "classify_request")

    graph.add_conditional_edges(
        "classify_request",
        route_request,
        {
            "menu": "call_menu_agent",
            "order": "call_order_agent",
            "order_native": "call_order_agent_native",
            "sum": "call_calculator_agent",
            "other": "handle_other",
        },
    )

    graph.add_edge("call_menu_agent", "format_response")
    graph.add_edge("call_order_agent", "format_response")
    graph.add_edge("call_order_agent_native", "format_response")
    graph.add_edge("call_calculator_agent", "format_response")
    graph.add_edge("handle_other", "format_response")
    graph.add_edge("format_response", END)
    # return graph.compile(checkpointer=InMemorySaver())
    return graph.compile(checkpointer=checkpointer)

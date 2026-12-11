from typing import TypedDict
from langgraph.graph import StateGraph, START, END


class State(TypedDict):
    text: str
    category: str
    result: str
    history: str


def classify(state: State) -> dict:
    text = state["text"].lower().strip()
    if text in ["salut", "hello", "hi", "buna", "bună"]:
        category = "greeting"
    elif text in ["help", "ajutor", "help me"]:
        category = "help"
    else:
        category = "unknown"
    return {"category": category}


def greeting_response(state: State) -> dict:
    return {"result": "Hello! Nice to meet you!"}


def help_response(state: State) -> dict:
    return {"result": "I can help you with questions. What would you like to know?"}


def unknown_response(state: State) -> dict:
    return {"result": "Sorry, I don't understand your message."}


def route_by_category(state: State) -> str:
    return state["category"]


def change_category(state: State) -> dict:
    category = state["category"] + "1111"
    return {"category": category}


def change_history(state: State) -> dict:
    return {"history": "I am historyy."}


graph = StateGraph(State)

graph.add_node("classify", classify)
graph.add_node("greeting_response", greeting_response)
graph.add_node("help_response", help_response)
graph.add_node("unknown_response", unknown_response)
graph.add_node("change_category", change_category)
graph.add_node("change_history", change_history)

graph.add_edge(START, "classify")

graph.add_conditional_edges(
    "classify",
    route_by_category,
    {
        "greeting": "greeting_response",
        "help": "help_response",
        "unknown": "unknown_response",
    },
)

graph.add_edge("greeting_response", "change_category")
graph.add_edge("help_response", "change_category")
graph.add_edge("unknown_response", "change_category")
graph.add_edge("change_category", "change_history")
graph.add_edge("change_history", END)

compiled = graph.compile()


if __name__ == "__main__":
    messages = ["Salut", "Hello", "Help me", "What is LangGraph?"]

    for message in messages:
        initial_state = {"text": message, "category": "", "result": "", "history": ""}
        # result = compiled.invoke(initial_state)
        print(f"\nMessage: {message}")
        # print(f"Category: {result['category']}")
        # print(f"Result: {result['result']}")
        # print(f"History: {result['history']}")
        for node_output in compiled.stream(initial_state, stream_mode="values"):
            print(node_output)

    # print("\nGRAPH DIAGRAM:")
    # print(compiled.get_graph().draw_mermaid())

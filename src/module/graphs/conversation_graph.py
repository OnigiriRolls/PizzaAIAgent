from typing import TypedDict
from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.memory import InMemorySaver


class ConversationState(TypedDict, total=False):
    message: str
    history: list[str]
    available_laptops: list[dict]
    selected_laptop: dict
    result: str


AVAILABLE_LAPTOPS = [
    {
        "id": 1010,
        "name": "Lenovo ThinkPad E14",
        "year": 2023,
    },
    {
        "id": 1011,
        "name": "HP ProBook 450 G10",
        "year": 2023,
    },
    {
        "id": 1012,
        "name": "Dell Latitude 5450",
        "year": 2024,
    },
]


def handle_message(state: ConversationState) -> dict:
    message = state["message"].lower().strip()
    history = state.get("history", [])

    updates = {"history": history + [state["message"]]}

    if "available laptops" in message:
        updates["available_laptops"] = AVAILABLE_LAPTOPS
        updates["result"] = "Available laptops: " + ", ".join(
            laptop["name"] for laptop in AVAILABLE_LAPTOPS
        )

    elif "newest" in message:
        laptops = state.get("available_laptops", [])

        if not laptops:
            updates["result"] = (
                "I don't have a previous laptop search in this conversation. "
                "Please ask me to search for available laptops first."
            )
        else:
            newest = max(laptops, key=lambda laptop: laptop["year"])

            updates["selected_laptop"] = newest
            updates["result"] = (
                f"The newest laptop is {newest['name']} " f"({newest['year']})."
            )

    elif "asset id" in message:
        laptop = state.get("selected_laptop")

        if not laptop:
            updates["result"] = (
                "I don't know which laptop you are referring to. "
                "Please ask me to search for laptops first."
            )
        else:
            updates["result"] = f"The asset ID of {laptop['name']} is {laptop['id']}."

    else:
        updates["result"] = "I don't understand your request."

    return updates


graph = StateGraph(ConversationState)
graph.add_node("handle_message", handle_message)

graph.add_edge(START, "handle_message")
graph.add_edge("handle_message", END)

compiled = graph.compile(checkpointer=InMemorySaver())


def send_message(thread_id: str, message: str):
    config = {"configurable": {"thread_id": thread_id}}
    result = compiled.invoke({"message": message}, config=config)
    print(f"\nThread: {thread_id}")
    print(f"Message: {message}")
    print(f"Result: {result['result']}")
    print(f"History: {result['history']}")
    snapshot = compiled.get_state(config)
    print(snapshot.values)


if __name__ == "__main__":
    send_message("conversation-1", "Show me the available laptops.")
    send_message("conversation-1", "Which one is the newest?")
    send_message("conversation-2", "Which one is the newest?")

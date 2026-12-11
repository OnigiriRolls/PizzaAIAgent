from src.module.graphs.conversation_graph import compiled

thread_owners = {}


def process_message(user_id: int, thread_id: str, message: str) -> dict:
    owner_id = thread_owners.get(thread_id)
    if owner_id is not None and owner_id != user_id:
        raise PermissionError("You do not own this conversation.")
    if owner_id is None:
        thread_owners[thread_id] = user_id
    config = {"configurable": {"thread_id": thread_id}}
    result = compiled.invoke({"message": message}, config=config)
    return {
        "result": result["result"],
        "history": result["history"],
    }

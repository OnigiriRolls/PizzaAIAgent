from src.module.graphs.agent_graph import create_graph
from src.module.agent.asset_agent import create_agent


class AgentGraphService:
    def __init__(self):
        self.agent = create_agent()
        self.graph = create_graph(self.agent)
        self.thread_owners = {}

    def process_message(self, user_id: int, thread_id: str, message: str) -> dict:
        owner_id = self.thread_owners.get(thread_id)
        if owner_id is not None and owner_id != user_id:
            raise PermissionError("You do not own this conversation.")
        if owner_id is None:
            self.thread_owners[thread_id] = user_id
        config = {"configurable": {"thread_id": thread_id, "user_id": user_id}}
        result = self.graph.invoke({"message": message}, config=config)
        return {"thread_id": thread_id, "answer": result["answer"]}

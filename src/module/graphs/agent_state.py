from typing import TypedDict, Literal


class AgentState(TypedDict, total=False):
    message: str
    history: list
    route: Literal["menu", "order", "other"]
    answer: str
    order: dict | None

    use_native_approval: bool
    native_history: list
    native_pending_action: dict | None

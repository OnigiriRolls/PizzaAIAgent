from typing import Any, Literal
from uuid import uuid4

from pydantic import BaseModel, Field


class PendingAction(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid4()))
    thread_id: str
    user_id: int
    tool: str
    args: dict[str, Any]
    review: dict[str, Any]
    status: Literal["pending", "approved", "rejected", "superseded"] = "pending"

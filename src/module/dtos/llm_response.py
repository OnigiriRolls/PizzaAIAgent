from typing import Literal

from pydantic import BaseModel, Field


class LlmResponse(BaseModel):
    category: Literal["BUG", "FEATURE", "OTHER"]
    summary: str = Field(min_length=1)
    confidence: float = Field(ge=0, le=1)
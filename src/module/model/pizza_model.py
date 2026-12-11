from enum import Enum
from typing import List, Optional
from pydantic import BaseModel, Field, model_validator


class RequestType(str, Enum):
    MENU = "menu"
    ORDER = "order"
    SUM = "sum"
    OTHER = "other"


class ClassificationResult(BaseModel):
    request_type: RequestType


class OrderItem(BaseModel):
    pizza_id: int
    pizza_name: str
    quantity: int = Field(gt=0)
    unit_price: float = Field(ge=0)


class Order(BaseModel):
    items: List[OrderItem]
    total_price: float = Field(ge=0)
    status: str = "draft"


class OrderAgentResult(BaseModel):
    order: Optional[Order] = None
    clarification_question: Optional[str] = None

    @model_validator(mode="after")
    def validate_result(self):
        has_order = self.order is not None
        has_question = self.clarification_question is not None
        if has_order == has_question:
            raise ValueError(
                "Result must contain either an order or a clarification question."
            )
        return self

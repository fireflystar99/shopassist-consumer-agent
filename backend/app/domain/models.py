from datetime import date
from typing import Literal

from pydantic import BaseModel, Field


class Product(BaseModel):
    id: str
    name: str
    description: str


class Order(BaseModel):
    id: str
    user_id: str
    product: Product
    status: str
    delivered_on: date
    return_window_days: int = 7


class AgentRoute(BaseModel):
    specialist: Literal["order", "product", "after_sales", "clarify"]
    reason: str


class OrderAnswer(BaseModel):
    order_id: str
    status: str
    delivered_on: date | None = None
    product_name: str = ""


class ProductAnswer(BaseModel):
    product_id: str
    name: str
    description: str


class AfterSalesDecision(BaseModel):
    order_id: str
    eligible: bool
    action: Literal["return_guidance", "exchange_guidance", "manual_consultation", "not_eligible"]
    reason: str
    next_steps: list[str] = Field(default_factory=list)

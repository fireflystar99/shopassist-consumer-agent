import json
import re
from collections.abc import AsyncIterator

from fastapi import APIRouter
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, Field

from app.agents.support import LocalSupportService
from app.data.demo_repository import DemoRepository
from app.services.eligibility import evaluate_eligibility

router = APIRouter(prefix="/api/chat", tags=["客服"])
ORDER_ID_PATTERN = re.compile(r"\bA\d{4}\b", re.IGNORECASE)


class ChatRequest(BaseModel):
    user_id: str = Field(min_length=1)
    message: str = Field(min_length=1, max_length=500)


def encode_event(event: str, data: dict[str, object]) -> str:
    return f"event: {event}\ndata: {json.dumps(data, ensure_ascii=False)}\n\n"


async def support_events(request: ChatRequest) -> AsyncIterator[str]:
    repository = DemoRepository()
    route = LocalSupportService().route(request.message)
    yield encode_event("route", route.model_dump())

    match = ORDER_ID_PATTERN.search(request.message)
    order_id = match.group(0).upper() if match else ""
    order = repository.get_order_for_user(request.user_id, order_id) if order_id else None
    tool_result: dict[str, object] = {"order_id": order_id}
    if order:
        tool_result["order"] = {
            "id": order.id,
            "product_name": order.product.name,
            "status": order.status,
            "delivered_on": order.delivered_on.isoformat(),
        }
    yield encode_event("tool_result", tool_result)

    if route.specialist == "after_sales":
        answer = evaluate_eligibility(order)
        yield encode_event("answer", answer.model_dump())
    elif route.specialist == "product":
        product = repository.get_product_by_name(request.message)
        text = product.description if product else "请告诉我想了解的商品名称。"
        yield encode_event("answer", {"text": text})
    elif route.specialist == "order":
        text = f"订单 {order.id} 当前状态：{order.status}。" if order else "订单不存在或不属于当前用户。"
        yield encode_event("answer", {"text": text})
    else:
        yield encode_event("answer", {"text": "我可以帮你查询订单、了解商品，或判断售后资格。请提供订单号或具体问题。"})
    yield encode_event("done", {})


@router.post("/stream")
async def stream_chat(request: ChatRequest) -> StreamingResponse:
    return StreamingResponse(support_events(request), media_type="text/event-stream")

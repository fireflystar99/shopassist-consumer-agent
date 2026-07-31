import json
from collections.abc import AsyncIterator
from dataclasses import dataclass

from fastapi import APIRouter
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, Field
from pydantic_ai import Agent
from pydantic_ai.messages import ToolCallPart, ToolReturnPart

from app.agents.after_sales_agent import build_after_sales_agent
from app.agents.demo import make_demo_model
from app.agents.order_agent import build_order_agent
from app.agents.product_agent import build_product_agent
from app.agents.support import LocalSupportService
from app.agents.supervisor import build_supervisor_agent
from app.config import ModelRuntime, build_runtime
from app.data.demo_repository import DemoRepository
from app.domain.models import AfterSalesDecision, AgentRoute, OrderAnswer, ProductAnswer
from app.services.composer import AnswerComposer

router = APIRouter(prefix="/api/chat", tags=["客服"])


class ChatRequest(BaseModel):
    user_id: str = Field(min_length=1)
    message: str = Field(min_length=1, max_length=500)


def encode_event(event: str, data: dict[str, object]) -> str:
    return f"event: {event}\ndata: {json.dumps(data, ensure_ascii=False)}\n\n"


@dataclass
class AgentSet:
    supervisor: Agent[None, AgentRoute]
    order: Agent[None, OrderAnswer]
    product: Agent[None, ProductAnswer]
    after_sales: Agent[None, AfterSalesDecision]


def build_agent_set(runtime: ModelRuntime, repository: DemoRepository, user_id: str) -> AgentSet:
    if runtime.mode == "llm":
        model = runtime.llm_model
        return AgentSet(
            supervisor=build_supervisor_agent(model),
            order=build_order_agent(model, repository, user_id),
            product=build_product_agent(model, repository),
            after_sales=build_after_sales_agent(model, repository, user_id),
        )
    service = LocalSupportService(repository)
    return AgentSet(
        supervisor=build_supervisor_agent(make_demo_model("supervisor", service)),
        order=build_order_agent(make_demo_model("order", service), repository, user_id),
        product=build_product_agent(make_demo_model("product", service), repository),
        after_sales=build_after_sales_agent(make_demo_model("after_sales", service), repository, user_id),
    )


async def _flow(
    agent_set: AgentSet,
    mode: str,
    request: ChatRequest,
) -> AsyncIterator[str]:
    route_result = await agent_set.supervisor.run(request.message)
    route = route_result.output
    yield encode_event(
        "route",
        {"route": route.specialist, "reason": route.reason, "mode": mode},
    )

    agent_name = ""
    specialist_result = None
    if route.specialist == "order":
        specialist_result = await agent_set.order.run(request.message)
        agent_name = "order"
    elif route.specialist == "product":
        specialist_result = await agent_set.product.run(request.message)
        agent_name = "product"
    elif route.specialist == "after_sales":
        specialist_result = await agent_set.after_sales.run(request.message)
        agent_name = "after_sales"

    if specialist_result is not None:
        for message in specialist_result.all_messages():
            for part in message.parts:
                if isinstance(part, ToolCallPart) and part.tool_name != "final_result":
                    yield encode_event(
                        "tool_call",
                        {"agent": agent_name, "tool": part.tool_name, "args": part.args},
                    )
                elif isinstance(part, ToolReturnPart) and part.tool_name != "final_result":
                    yield encode_event(
                        "tool_result",
                        {"agent": agent_name, "tool": part.tool_name, "result": part.content},
                    )

    answer_obj = specialist_result.output if specialist_result is not None else None
    text = AnswerComposer.compose(route, answer_obj)
    answer_data: dict[str, object] = {"text": text}
    if isinstance(answer_obj, AfterSalesDecision):
        answer_data["decision"] = answer_obj.model_dump()
    yield encode_event("answer", answer_data)
    yield encode_event("done", {})


async def support_events(request: ChatRequest) -> AsyncIterator[str]:
    repository = DemoRepository()
    runtime = build_runtime()
    try:
        agent_set = build_agent_set(runtime, repository, request.user_id)
        async for chunk in _flow(agent_set, runtime.mode, request):
            yield chunk
    except Exception:
        # 模型调用失败：发 fallback 后切换本地确定性流程，保证请求仍能完成。
        demo_set = build_agent_set(ModelRuntime(mode="demo"), repository, request.user_id)
        yield encode_event(
            "fallback",
            {"mode": "demo", "reason": "模型调用失败，已切换为本地确定性流程。"},
        )
        async for chunk in _flow(demo_set, "demo", request):
            yield chunk


@router.post("/stream")
async def stream_chat(request: ChatRequest) -> StreamingResponse:
    return StreamingResponse(support_events(request), media_type="text/event-stream")

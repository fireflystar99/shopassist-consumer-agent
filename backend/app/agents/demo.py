"""demo 模式的 FunctionModel 回调。

无模型 Key 时，每个专家 Agent 使用一个本地 FunctionModel。回调解析用户输入，
驱动 Agent 内绑定的真实工具执行，然后把工具结果组装为结构化 final_result，
从而在无网络情况下复现"路由 -> 工具调用 -> 结构化输出"的完整链路。
"""

from pydantic_ai.models.function import FunctionModel
from pydantic_ai.messages import (
    ModelResponse,
    ToolCallPart,
    ToolReturnPart,
    UserPromptPart,
)

from app.agents.support import LocalSupportService

_SPECIALISTS = ("supervisor", "order", "product", "after_sales")


def _user_text(messages: list) -> str:
    for message in messages:
        for part in getattr(message, "parts", []):
            if isinstance(part, UserPromptPart):
                return part.content if isinstance(part.content, str) else str(part.content)
    return ""


def _tool_returns(messages: list) -> list[ToolReturnPart]:
    return [
        part
        for message in messages
        for part in getattr(message, "parts", [])
        if isinstance(part, ToolReturnPart)
    ]


def _final_result(agent_info, payload: dict) -> ModelResponse:
    name = agent_info.output_tools[0].name
    return ModelResponse(parts=[ToolCallPart(tool_name=name, args=payload, tool_call_id="demo-final")])


def _tool_call(name: str, args: dict) -> ModelResponse:
    return ModelResponse(parts=[ToolCallPart(tool_name=name, args=args, tool_call_id="demo-tool")])


def _make_callback(specialist: str, service: LocalSupportService):
    if specialist not in _SPECIALISTS:
        raise ValueError(f"unknown demo specialist: {specialist}")

    def callback(messages: list, agent_info) -> ModelResponse:
        text = _user_text(messages)
        returns = _tool_returns(messages)
        next_step = len(returns)

        if specialist == "supervisor":
            return _final_result(agent_info, service.route(text).model_dump())

        if specialist == "order":
            order_id = service.find_order_id(text)
            if next_step == 0:
                return _tool_call("get_order_for_user", {"order_id": order_id})
            data = returns[0].content or None
            payload = {
                "order_id": order_id,
                "status": data["status"] if data else "",
                "delivered_on": data.get("delivered_on") if data else None,
                "product_name": data["product_name"] if data else "",
            }
            return _final_result(agent_info, payload)

        if specialist == "product":
            if next_step == 0:
                return _tool_call("get_product_by_name", {"query": text})
            data = returns[0].content or None
            payload = {
                "product_id": data["product_id"] if data else "",
                "name": data["name"] if data else "",
                "description": data["description"] if data else "未找到相关商品，请换个关键词。",
            }
            return _final_result(agent_info, payload)

        # after_sales：先查订单，再评估资格
        if specialist == "after_sales":
            order_id = service.find_order_id(text)
            if next_step == 0:
                return _tool_call("get_order_for_user", {"order_id": order_id})
            if next_step == 1:
                return _tool_call("evaluate_after_sales", {"order_id": order_id})
            decision = returns[1].content
            return _final_result(agent_info, decision)

    return callback


def make_demo_model(specialist: str, service: LocalSupportService) -> FunctionModel:
    return FunctionModel(_make_callback(specialist, service), model_name="demo")

import json

from fastapi.testclient import TestClient

from app.main import app


def _events(payload: dict) -> list[dict]:
    response = TestClient(app).post("/api/chat/stream", json=payload)
    assert response.status_code == 200
    assert response.headers["content-type"].startswith("text/event-stream")
    events: list[dict] = []
    for block in response.text.split("\n\n"):
        lines = block.splitlines()
        event_line = next((line for line in lines if line.startswith("event: ")), None)
        data_line = next((line for line in lines if line.startswith("data: ")), None)
        if event_line and data_line:
            events.append({"type": event_line[7:], "data": json.loads(data_line[6:])})
    return events


def test_chat_stream_emits_full_event_sequence() -> None:
    events = _events({"user_id": "u-001", "message": "订单 A1001 可以退吗？"})

    assert [event["type"] for event in events] == [
        "route",
        "tool_call",
        "tool_result",
        "tool_call",
        "tool_result",
        "answer",
        "done",
    ]


def test_route_event_includes_mode() -> None:
    events = _events({"user_id": "u-001", "message": "订单 A1001 可以退吗？"})

    route = events[0]["data"]
    assert route["route"] == "after_sales"
    assert route["mode"] == "demo"
    assert "reason" in route


def test_after_sales_flow_uses_both_tools() -> None:
    events = _events({"user_id": "u-001", "message": "订单 A1001 可以退吗？"})

    tool_calls = [e for e in events if e["type"] == "tool_call"]
    assert [call["data"]["tool"] for call in tool_calls] == [
        "get_order_for_user",
        "evaluate_after_sales",
    ]
    assert all(call["data"]["agent"] == "after_sales" for call in tool_calls)
    answer = next(e for e in events if e["type"] == "answer")
    assert answer["data"]["decision"]["eligible"] is True


def test_product_question_uses_product_tool() -> None:
    events = _events({"user_id": "u-001", "message": "智能门锁 Pro 有什么功能？"})

    assert [e["type"] for e in events] == ["route", "tool_call", "tool_result", "answer", "done"]
    tool = next(e for e in events if e["type"] == "tool_call")
    assert tool["data"]["tool"] == "get_product_by_name"
    assert tool["data"]["agent"] == "product"


def test_order_question_uses_order_tool() -> None:
    events = _events({"user_id": "u-001", "message": "订单 A1002 到哪里了？"})

    tool = next(e for e in events if e["type"] == "tool_call")
    assert tool["data"]["tool"] == "get_order_for_user"
    assert tool["data"]["agent"] == "order"
    answer = next(e for e in events if e["type"] == "answer")
    assert "A1002" in answer["data"]["text"]


def test_clarify_flow_has_no_tool_calls() -> None:
    events = _events({"user_id": "u-001", "message": "你好"})

    assert [e["type"] for e in events] == ["route", "answer", "done"]
    assert events[0]["data"]["route"] == "clarify"


def test_chat_stream_does_not_expose_another_users_order() -> None:
    events = _events({"user_id": "u-002", "message": "订单 A1001 可以退吗？"})

    answer = next(e for e in events if e["type"] == "answer")
    assert "不符合退货条件" in answer["data"]["text"]
    assert "已签收" not in answer["data"]["text"]


def test_unauthorized_order_result_is_empty() -> None:
    events = _events({"user_id": "u-002", "message": "订单 A1001 到哪里了？"})

    tool_result = next(e for e in events if e["type"] == "tool_result")
    assert tool_result["data"]["result"] is None


def test_model_failure_emits_fallback_and_completes_locally(monkeypatch) -> None:
    import app.api.chat as chat_module
    from app.data.demo_repository import DemoRepository

    real_builder = chat_module.build_agent_set
    call_count = 0

    def failing_builder(runtime, repository, user_id):
        nonlocal call_count
        call_count += 1
        if call_count == 1:
            raise RuntimeError("模拟模型调用失败")
        return real_builder(runtime, repository, user_id)

    monkeypatch.setattr(chat_module, "build_agent_set", failing_builder)

    events = _events({"user_id": "u-001", "message": "订单 A1001 可以退吗？"})

    fallbacks = [e for e in events if e["type"] == "fallback"]
    assert len(fallbacks) == 1
    assert fallbacks[0]["data"]["mode"] == "demo"
    assert [e["type"] for e in events][-1] == "done"
    answers = [e for e in events if e["type"] == "answer"]
    assert len(answers) == 1
    assert "A1001" in answers[0]["data"]["text"]

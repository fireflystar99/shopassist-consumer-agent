from app.agents.memory import ConversationMemoryStore
from app.agents.orchestration import build_task_plan
from fastapi.testclient import TestClient
from app.main import app
import json


def _stream_events(payload: dict) -> list[dict]:
    response = TestClient(app).post("/api/chat/stream", json=payload)
    return [
        {"type": block.splitlines()[0][7:], "data": json.loads(block.splitlines()[1][6:])}
        for block in response.text.split("\n\n") if block.strip()
    ]


def test_memory_reuses_confirmed_order_for_follow_up() -> None:
    store = ConversationMemoryStore()
    store.record_order("s-1", "A1001")

    context = store.context_for("s-1", "那它可以退吗？")

    assert context.active_order_id == "A1001"
    assert "A1001" in context.summary


def test_memory_does_not_store_unconfirmed_text_as_fact() -> None:
    store = ConversationMemoryStore()
    store.record_user_message("s-1", "我的订单是 A9999，肯定可以退款")

    assert store.context_for("s-1", "帮我查订单").active_order_id is None


def test_composite_request_is_split_into_specialist_tasks() -> None:
    plan = build_task_plan("智能门锁 Pro 有什么功能，同时订单 A1001 可以退吗？")

    assert [task.specialist for task in plan.tasks] == ["product", "after_sales"]
    assert plan.goal == "完成 2 个用户诉求"


def test_follow_up_uses_memory_order_in_after_sales_task() -> None:
    plan = build_task_plan("那它可以退吗？", active_order_id="A1001")

    assert plan.tasks[0].specialist == "after_sales"
    assert "A1001" in plan.tasks[0].message


def test_stream_emits_memory_plan_observation_and_trace_for_follow_up() -> None:
    _stream_events({"user_id": "u-001", "session_id": "memory-e2e", "message": "订单 A1001 到哪里了？"})
    events = _stream_events({"user_id": "u-001", "session_id": "memory-e2e", "message": "那它可以退吗？"})

    assert [event["type"] for event in events][:3] == ["memory", "plan", "route"]
    assert any(event["type"] == "observation" for event in events)
    assert any(event["type"] == "reflection" for event in events)
    context = next(event for event in events if event["type"] == "context")
    assert context["data"]["specialist"] == "after_sales"
    assert "A1001" in context["data"]["summary"]
    assert events[-2]["type"] == "trace"
    assert "A1001" in next(event for event in events if event["type"] == "memory")["data"]["summary"]

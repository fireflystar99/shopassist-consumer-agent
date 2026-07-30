from fastapi.testclient import TestClient

from app.main import app


def test_chat_stream_emits_route_tool_answer_and_done() -> None:
    response = TestClient(app).post(
        "/api/chat/stream",
        json={"user_id": "u-001", "message": "订单 A1001 可以退吗？"},
    )

    assert response.status_code == 200
    assert response.headers["content-type"].startswith("text/event-stream")
    assert [line for line in response.text.splitlines() if line.startswith("event: ")] == [
        "event: route",
        "event: tool_result",
        "event: answer",
        "event: done",
    ]


def test_chat_stream_does_not_expose_another_users_order() -> None:
    response = TestClient(app).post(
        "/api/chat/stream",
        json={"user_id": "u-002", "message": "订单 A1001 可以退吗？"},
    )

    assert "订单不存在或不属于当前用户" in response.text

from app.agents.knowledge import KnowledgeBase
from app.agents.guardrails import validate_response
from fastapi.testclient import TestClient
from app.main import app


def test_knowledge_search_returns_cited_policy_for_after_sales() -> None:
    results = KnowledgeBase().search("订单 A1001 可以退吗")

    assert results
    assert results[0].source == "售后服务规则 v1.0"


def test_guardrail_blocks_unsupported_write_promise() -> None:
    result = validate_response("我已经为你创建退款并完成打款。", evidence_count=0)

    assert result.safe is False
    assert "写操作" in result.reason


def test_enhanced_stream_emits_cited_knowledge_and_guardrail_status() -> None:
    response = TestClient(app).post("/api/chat/stream", json={"user_id": "u-001", "session_id": "rag-e2e", "message": "智能门锁 Pro 有什么功能？"})

    assert "event: sources" in response.text
    assert "智能门锁 Pro 产品说明 v1.0" in response.text
    assert "event: guardrail" in response.text

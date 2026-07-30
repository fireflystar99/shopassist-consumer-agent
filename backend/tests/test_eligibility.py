from app.data.demo_repository import DemoRepository
from app.services.eligibility import evaluate_eligibility


def test_delivered_order_within_return_window_gets_return_guidance() -> None:
    decision = evaluate_eligibility(DemoRepository().get_order_for_user("u-001", "A1001"))

    assert decision.eligible is True
    assert decision.action == "return_guidance"
    assert decision.order_id == "A1001"


def test_unknown_order_does_not_disclose_details() -> None:
    decision = evaluate_eligibility(None)

    assert decision.eligible is False
    assert decision.reason == "订单不存在或不属于当前用户。"

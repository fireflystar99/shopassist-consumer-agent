from app.agents.support import LocalSupportService, route_message
from app.data.demo_repository import DemoRepository


def _service() -> LocalSupportService:
    return LocalSupportService(DemoRepository())


def test_return_question_routes_to_after_sales_agent() -> None:
    assert _service().route("订单 A1001 可以退吗？").specialist == "after_sales"


def test_product_question_routes_to_product_agent() -> None:
    assert _service().route("智能门锁 Pro 有什么功能？").specialist == "product"


def test_order_question_routes_to_order_agent() -> None:
    assert _service().route("订单 A1001 到哪里了？").specialist == "order"


def test_ambiguous_question_routes_to_clarify() -> None:
    assert route_message("你好").specialist == "clarify"


def test_route_reason_is_provided() -> None:
    route = _service().route("可以退货吗")
    assert route.reason


def test_find_order_id_extracts_uppercase_id() -> None:
    assert _service().find_order_id("订单 a1001 可以退吗") == "A1001"


def test_find_order_id_returns_empty_when_missing() -> None:
    assert _service().find_order_id("我的订单到哪里了") == ""

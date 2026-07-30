from app.agents.support import LocalSupportService


def test_return_question_routes_to_after_sales_agent() -> None:
    assert LocalSupportService().route("订单 A1001 可以退吗？").specialist == "after_sales"


def test_product_question_routes_to_product_agent() -> None:
    assert LocalSupportService().route("智能门锁有什么功能？").specialist == "product"

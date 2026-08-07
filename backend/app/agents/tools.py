"""专家 Agent 的工具注册表。

每个专家只接收本职责所需的工具。所有订单读取都经过
`DemoRepository.get_order_for_user`，订单不存在与越权返回同一安全结果。
"""

from collections.abc import Callable

from app.data.demo_repository import DemoRepository
from app.services.eligibility import evaluate_eligibility


def make_order_tools(repository: DemoRepository, user_id: str) -> list[Callable[..., object]]:
    """订单读取工具。只返回脱敏的订单字段。"""

    def get_order_for_user(order_id: str) -> dict | None:
        order = repository.get_order_for_user(user_id, order_id)
        if order is None:
            return None
        return {
            "order_id": order.id,
            "product_name": order.product.name,
            "status": order.status,
            "delivered_on": order.delivered_on.isoformat(),
        }

    return [get_order_for_user]


def make_product_tools(repository: DemoRepository) -> list[Callable[..., object]]:
    """商品查询工具。只查询内置演示商品。"""

    def get_product_by_name(query: str) -> dict | None:
        product = repository.get_product_by_name(query)
        if product is None:
            return None
        return {
            "product_id": product.id,
            "name": product.name,
            "description": product.description,
        }

    return [get_product_by_name]


def make_after_sales_tools(repository: DemoRepository, user_id: str) -> list[Callable[..., object]]:
    """售后资格工具：订单读取 + 资格规则。不注册任何退款/退货/建单工具。"""

    def get_order_for_user(order_id: str) -> dict | None:
        order = repository.get_order_for_user(user_id, order_id)
        if order is None:
            return None
        return {
            "order_id": order.id,
            "product_name": order.product.name,
            "status": order.status,
            "delivered_on": order.delivered_on.isoformat(),
        }

    def evaluate_after_sales(order_id: str) -> dict:
        order = repository.get_order_for_user(user_id, order_id)
        decision = evaluate_eligibility(order)
        return decision.model_dump()

    return [get_order_for_user, evaluate_after_sales]

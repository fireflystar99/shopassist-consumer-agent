import re
from datetime import date

from app.data.demo_repository import DemoRepository
from app.domain.models import (
    AfterSalesDecision,
    AgentRoute,
    Order,
    OrderAnswer,
    ProductAnswer,
)
from app.services.eligibility import evaluate_eligibility

ORDER_ID_PATTERN = re.compile(r"\bA\d{4}\b", re.IGNORECASE)


def route_message(message: str) -> AgentRoute:
    if any(token in message for token in ("退", "换", "售后", "退款", "退货")):
        return AgentRoute(specialist="after_sales", reason="消息包含售后关键词")
    if any(token in message for token in ("订单", "物流", "签收", "到哪")):
        return AgentRoute(specialist="order", reason="消息包含订单关键词")
    if any(token in message for token in ("商品", "门锁", "功能", "参数", "介绍")):
        return AgentRoute(specialist="product", reason="消息包含商品关键词")
    return AgentRoute(specialist="clarify", reason="无法确定意图，需要澄清")


class LocalSupportService:
    """无模型时的确定性流程。demo 模式的 FunctionModel 调用这些方法。"""

    def __init__(self, repository: DemoRepository) -> None:
        self._repository = repository

    def route(self, message: str) -> AgentRoute:
        return route_message(message)

    def find_order_id(self, message: str) -> str:
        match = ORDER_ID_PATTERN.search(message)
        return match.group(0).upper() if match else ""

    def get_order(self, user_id: str, order_id: str) -> Order | None:
        return self._repository.get_order_for_user(user_id, order_id)

    def get_product(self, query: str) -> ProductAnswer | None:
        product = self._repository.get_product_by_name(query)
        if product is None:
            return None
        return ProductAnswer(
            product_id=product.id,
            name=product.name,
            description=product.description,
        )

    def evaluate(self, user_id: str, order_id: str) -> AfterSalesDecision:
        return evaluate_eligibility(self.get_order(user_id, order_id))

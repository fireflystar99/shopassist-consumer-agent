"""Answer Composer：把路由和专家的结构化结果转换为中文面向消费者的答复。

不自行编造订单信息或资格结论，只依据专家输出的结构化字段拼装文本。
"""

from app.domain.models import (
    AfterSalesDecision,
    AgentRoute,
    OrderAnswer,
    ProductAnswer,
)


class AnswerComposer:
    @staticmethod
    def for_clarify(route: AgentRoute) -> str:
        return "请告诉我具体要查询的订单号（例如 A1001）或想了解的商品，我可以帮你查询订单、了解商品，或判断售后资格。"

    @staticmethod
    def for_order(route: AgentRoute, answer: OrderAnswer) -> str:
        if not answer.status:
            return "没有查询到该订单，或该订单不属于当前账号。请核对订单号后重试。"
        text = f"订单 {answer.order_id} 当前状态：{answer.status}。"
        if answer.product_name:
            text += f"商品：{answer.product_name}。"
        if answer.delivered_on:
            text += f"签收日期：{answer.delivered_on.isoformat()}。"
        return text

    @staticmethod
    def for_product(route: AgentRoute, answer: ProductAnswer) -> str:
        if not answer.product_id:
            return "未找到相关商品，请换个关键词试试，例如“智能门锁 Pro”。"
        return f"{answer.name}：{answer.description}"

    @staticmethod
    def for_after_sales(route: AgentRoute, decision: AfterSalesDecision) -> str:
        if decision.eligible:
            text = f"订单 {decision.order_id} 符合退货条件：{decision.reason}"
        else:
            text = f"订单 {decision.order_id} 不符合退货条件：{decision.reason}"
        if decision.next_steps:
            text += "\n\n下一步：" + "；".join(decision.next_steps)
        return text

    @staticmethod
    def compose(route: AgentRoute, result: object | None) -> str:
        if route.specialist == "order" and isinstance(result, OrderAnswer):
            return AnswerComposer.for_order(route, result)
        if route.specialist == "product" and isinstance(result, ProductAnswer):
            return AnswerComposer.for_product(route, result)
        if route.specialist == "after_sales" and isinstance(result, AfterSalesDecision):
            return AnswerComposer.for_after_sales(route, result)
        return AnswerComposer.for_clarify(route)

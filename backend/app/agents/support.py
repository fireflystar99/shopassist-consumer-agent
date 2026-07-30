from pydantic_ai import Agent

from app.domain.models import AfterSalesDecision, RouteResult


def build_triage_agent(model: str = "test") -> Agent[None, RouteResult]:
    return Agent(
        model,
        output_type=RouteResult,
        instructions="你是电商客服分诊助手。仅输出订单、商品、售后或澄清四类路由。",
    )


def build_after_sales_agent(model: str = "test") -> Agent[None, AfterSalesDecision]:
    return Agent(
        model,
        output_type=AfterSalesDecision,
        instructions="你是售后资格助手。只给出资格判断与下一步指引，不执行退款或创建工单。",
    )


class LocalSupportService:
    def route(self, message: str) -> RouteResult:
        if any(token in message for token in ("退", "换", "售后", "退款")):
            return RouteResult(specialist="after_sales")
        if any(token in message for token in ("订单", "物流", "签收")):
            return RouteResult(specialist="order")
        if any(token in message for token in ("商品", "门锁", "功能", "参数")):
            return RouteResult(specialist="product")
        return RouteResult(specialist="clarify")

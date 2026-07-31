from pydantic_ai import Agent

from app.agents.tools import make_after_sales_tools
from app.data.demo_repository import DemoRepository
from app.domain.models import AfterSalesDecision


def build_after_sales_agent(
    model: object,
    repository: DemoRepository,
    user_id: str,
) -> Agent[None, AfterSalesDecision]:
    return Agent(
        model,
        output_type=AfterSalesDecision,
        system_prompt=(
            "你是售后资格专家。只能调用 get_order_for_user 和 evaluate_after_sales 工具，"
            "根据订单签收时间判断是否在退货期限内，输出资格结论与下一步指引。"
            "你没有创建退款、退货或工单的权限，不要承诺任何写操作。"
        ),
        tools=make_after_sales_tools(repository, user_id),
    )

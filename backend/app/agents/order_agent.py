from pydantic_ai import Agent

from app.agents.tools import make_order_tools
from app.data.demo_repository import DemoRepository
from app.domain.models import OrderAnswer


def build_order_agent(model: object, repository: DemoRepository, user_id: str) -> Agent[None, OrderAnswer]:
    return Agent(
        model,
        output_type=OrderAnswer,
        system_prompt=(
            "你是订单查询专家。只能调用 get_order_for_user 工具查询当前用户的订单，"
            "返回订单状态和配送信息。查询不到订单时输出空 result 并说明订单不存在。"
        ),
        tools=make_order_tools(repository, user_id),
    )

from pydantic_ai import Agent

from app.domain.models import AgentRoute


def build_supervisor_agent(model: object) -> Agent[None, AgentRoute]:
    return Agent(
        model,
        output_type=AgentRoute,
        system_prompt=(
            "你是电商客服的监督者，负责把用户问题路由到对应专家。"
            "只能输出 order、product、after_sales、clarify 四类路由。"
            "售后问题必须优先路由到 after_sales；订单类问题如果用户没有提供订单号，"
            "输出 clarify 并要求补充订单号。"
            "请用中文说明 reason。"
        ),
    )

from pydantic_ai import Agent

from app.agents.tools import make_product_tools
from app.data.demo_repository import DemoRepository
from app.domain.models import ProductAnswer


def build_product_agent(model: object, repository: DemoRepository) -> Agent[None, ProductAnswer]:
    return Agent(
        model,
        output_type=ProductAnswer,
        system_prompt=(
            "你是商品咨询专家。只能调用 get_product_by_name 工具查询内置商品，"
            "返回商品的参数或说明。没有匹配商品时输出空 result 并说明未找到。"
        ),
        tools=make_product_tools(repository),
    )

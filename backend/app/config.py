import os
from dataclasses import dataclass

from pydantic_ai.models.openai import OpenAIChatModel
from pydantic_ai.providers.openai import OpenAIProvider

_ENV_VARS = ("OPENAI_BASE_URL", "OPENAI_API_KEY", "OPENAI_MODEL")


@dataclass(frozen=True)
class ModelRuntime:
    mode: str  # "llm" | "demo"
    llm_model: object | None = None


def build_runtime() -> ModelRuntime:
    """根据环境变量选择模型运行时。

    三个 OPENAI_* 变量齐全 → mode=llm，使用 DeepSeek 的 OpenAI 兼容接口；
    任一缺失 → mode=demo，编排层使用本地确定性 FunctionModel。
    密钥不进入日志、SSE 或任何对外输出。
    """
    if all(os.getenv(key) for key in _ENV_VARS):
        provider = OpenAIProvider(
            base_url=os.environ["OPENAI_BASE_URL"],
            api_key=os.environ["OPENAI_API_KEY"],
        )
        return ModelRuntime(
            mode="llm",
            llm_model=OpenAIChatModel(os.environ["OPENAI_MODEL"], provider=provider),
        )
    return ModelRuntime(mode="demo")

"""可选冒烟脚本：仅在三个 OPENAI_* 环境变量齐全时调用一次真实模型。

用法：
    python smoke.py

不进入默认测试命令。缺少任一环境变量时直接跳过。
"""

import asyncio

from app.api.chat import ChatRequest, support_events
from app.config import build_runtime


async def _run() -> None:
    runtime = build_runtime()
    if runtime.mode != "llm":
        print("SKIP: 缺少 OPENAI_BASE_URL / OPENAI_API_KEY / OPENAI_MODEL，跳过真实模型调用。")
        return

    print("真实模型模式，调用一次 DeepSeek…")
    request = ChatRequest(user_id="u-001", message="订单 A1001 可以退吗？")
    events: list[str] = []
    async for chunk in support_events(request):
        events.append(chunk)
    print("".join(events))
    print("OK: 真实模型调用成功。")


if __name__ == "__main__":
    asyncio.run(_run())

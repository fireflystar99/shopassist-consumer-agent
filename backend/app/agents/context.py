"""Relevance-filtered context packets for specialist agents."""
from dataclasses import dataclass

from app.agents.memory import ConversationMemoryStore


@dataclass(frozen=True)
class ContextPacket:
    active_order_id: str | None
    prompt: str
    history_count: int
    truncated: bool


class ContextManager:
    def __init__(self, store: ConversationMemoryStore, max_history_turns: int = 4, max_chars: int = 600) -> None:
        self._store = store
        self._max_history_turns = max_history_turns
        self._max_chars = max_chars

    def for_specialist(self, session_id: str, specialist: str, _message: str) -> ContextPacket:
        facts: list[str] = []
        active_order = self._store.context_for(session_id, _message).active_order_id
        if specialist in {"order", "after_sales"} and active_order:
            facts.append(f"当前订单：{active_order}")
        if specialist == "product":
            product = self._store.latest_product(session_id)
            if product:
                facts.append(f"已咨询商品：{product}")
        turns = self._store.recent_turns(session_id, self._max_history_turns)
        history = " | ".join(turns)
        prompt = "；".join(facts)
        if history:
            prompt = f"{prompt}\n最近对话：{history}" if prompt else f"最近对话：{history}"
        truncated = len(prompt) > self._max_chars
        if truncated:
            prompt = prompt[: max(0, self._max_chars - 1)] + "…"
        return ContextPacket(active_order, prompt or "暂无相关上下文", len(turns), truncated)

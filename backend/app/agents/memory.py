"""Session-scoped, evidence-only memory for the demo and LLM flows."""
from dataclasses import dataclass, field


@dataclass
class MemoryContext:
    active_order_id: str | None
    summary: str


@dataclass
class _SessionMemory:
    active_order_id: str | None = None
    products: list[str] = field(default_factory=list)
    turns: list[str] = field(default_factory=list)


class ConversationMemoryStore:
    def __init__(self) -> None:
        self._sessions: dict[str, _SessionMemory] = {}

    def _session(self, session_id: str) -> _SessionMemory:
        return self._sessions.setdefault(session_id, _SessionMemory())

    def record_user_message(self, session_id: str, message: str) -> None:
        self._session(session_id).turns.append(message[:500])

    def record_order(self, session_id: str, order_id: str) -> None:
        self._session(session_id).active_order_id = order_id.upper()

    def record_product(self, session_id: str, product_name: str) -> None:
        memory = self._session(session_id)
        if product_name and product_name not in memory.products:
            memory.products.append(product_name)

    def context_for(self, session_id: str, _message: str) -> MemoryContext:
        memory = self._session(session_id)
        facts: list[str] = []
        if memory.active_order_id:
            facts.append(f"当前订单：{memory.active_order_id}")
        if memory.products:
            facts.append(f"已咨询商品：{memory.products[-1]}")
        return MemoryContext(memory.active_order_id, "；".join(facts) or "暂无已确认事实")

    def recent_turns(self, session_id: str, limit: int) -> list[str]:
        return self._session(session_id).turns[-limit:]

    def latest_product(self, session_id: str) -> str | None:
        products = self._session(session_id).products
        return products[-1] if products else None


memory_store = ConversationMemoryStore()

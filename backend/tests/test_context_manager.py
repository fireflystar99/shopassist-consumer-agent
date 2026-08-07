from app.agents.context import ContextManager
from app.agents.memory import ConversationMemoryStore


def test_context_manager_includes_only_relevant_facts_for_after_sales() -> None:
    store = ConversationMemoryStore()
    store.record_order("s-ctx", "A1001")
    store.record_product("s-ctx", "智能门锁 Pro")
    store.record_user_message("s-ctx", "我先咨询了门锁功能")
    store.record_user_message("s-ctx", "订单 A1001 到哪里了？")
    manager = ContextManager(store, max_history_turns=2)

    packet = manager.for_specialist("s-ctx", "after_sales", "那它可以退吗？")

    assert packet.active_order_id == "A1001"
    assert "当前订单：A1001" in packet.prompt
    assert "智能门锁 Pro" not in packet.prompt
    assert packet.history_count == 2


def test_context_manager_keeps_context_within_budget() -> None:
    store = ConversationMemoryStore()
    for index in range(10):
        store.record_user_message("s-budget", f"第 {index} 轮问题" + "x" * 100)
    manager = ContextManager(store, max_history_turns=10, max_chars=180)

    packet = manager.for_specialist("s-budget", "product", "介绍商品")

    assert len(packet.prompt) <= 180
    assert packet.truncated is True

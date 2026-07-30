<script setup lang="ts">
import { ref } from "vue";
import { streamChat } from "../services/chat";
import type { ChatMessage, OrderCard } from "../types";

const emit = defineEmits<{ order: [OrderCard] }>();
const prompt = ref("");
const isLoading = ref(false);
const messages = ref<ChatMessage[]>([{ role: "assistant", content: "你好，我可以查询订单、介绍商品，并判断售后资格。" }]);

function answerText(data: Record<string, unknown>): string {
  if (typeof data.text === "string") return data.text;
  if (typeof data.reason === "string") {
    const steps = Array.isArray(data.next_steps) ? `\n\n下一步：${data.next_steps.join("；")}` : "";
    return `${data.reason}${steps}`;
  }
  return "已完成查询。";
}

async function send(): Promise<void> {
  const content = prompt.value.trim();
  if (!content || isLoading.value) return;
  messages.value.push({ role: "user", content });
  prompt.value = "";
  isLoading.value = true;
  try {
    await streamChat(content, (event) => {
      if (event.type === "route") messages.value.push({ role: "assistant", content: "正在为你查询…", status: String(event.data.specialist ?? "") });
      if (event.type === "tool_result" && event.data.order && typeof event.data.order === "object") {
        const order = event.data.order as Record<string, unknown>;
        emit("order", { id: String(order.id), product_name: String(order.product_name), status: String(order.status), delivered_on: String(order.delivered_on) });
      }
      if (event.type === "answer") messages.value.push({ role: "assistant", content: answerText(event.data) });
    });
  } catch (error) {
    messages.value.push({ role: "assistant", content: error instanceof Error ? error.message : "服务暂时不可用。" });
  } finally {
    isLoading.value = false;
  }
}
</script>

<template>
  <section class="chat-panel" aria-label="客服对话">
    <div class="messages">
      <article v-for="(message, index) in messages" :key="index" :class="['message', message.role]">
        <span>{{ message.content }}</span>
      </article>
    </div>
    <form class="composer" @submit.prevent="send">
      <input v-model="prompt" aria-label="咨询内容" placeholder="例如：订单 A1001 可以退吗？" />
      <button :disabled="isLoading">{{ isLoading ? "查询中" : "发送" }}</button>
    </form>
  </section>
</template>

<style scoped>
.chat-panel{min-height:540px;background:#fff;border:1px solid #e6e8ee;border-radius:16px;display:flex;flex-direction:column;overflow:hidden}.messages{flex:1;padding:24px;display:flex;flex-direction:column;gap:14px}.message{white-space:pre-line;max-width:80%;padding:12px 15px;border-radius:14px;line-height:1.55}.assistant{background:#f1f5f9;color:#0f172a;align-self:flex-start}.user{background:#155e75;color:#fff;align-self:flex-end}.composer{border-top:1px solid #e6e8ee;padding:14px;display:flex;gap:10px}.composer input{flex:1;border:1px solid #cbd5e1;border-radius:10px;padding:12px;font:inherit}.composer button{border:0;border-radius:10px;background:#155e75;color:#fff;padding:0 18px;font:inherit;font-weight:600}.composer button:disabled{opacity:.6}
</style>

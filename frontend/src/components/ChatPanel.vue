<script setup lang="ts">
import { ref } from "vue";
import AgentTimeline from "./AgentTimeline.vue";
import { streamChat } from "../services/chat";
import type { ChatMessage, OrderCard, TimelineEntry } from "../types";

const emit = defineEmits<{ order: [OrderCard] }>();
const prompt = ref("");
const isLoading = ref(false);
const timeline = ref<TimelineEntry[]>([]);
const messages = ref<ChatMessage[]>([{ role: "assistant", content: "你好，我可以查询订单、介绍商品，并判断售后资格。" }]);
const sessionId = crypto.randomUUID();

function answerText(data: Record<string, unknown>): string {
  if (typeof data.text === "string") return data.text;
  if (typeof data.reason === "string") {
    const steps = Array.isArray(data.next_steps) ? `\n\n下一步：${data.next_steps.join("；")}` : "";
    return `${data.reason}${steps}`;
  }
  return "已完成查询。";
}

function toolArgsSummary(args: unknown): string {
  if (typeof args === "string") return args;
  if (args && typeof args === "object") return JSON.stringify(args);
  return String(args ?? "");
}

async function send(): Promise<void> {
  const content = prompt.value.trim();
  if (!content || isLoading.value) return;
  messages.value.push({ role: "user", content });
  prompt.value = "";
  isLoading.value = true;
  timeline.value = [];
  try {
    await streamChat(content, (event) => {
      const data = event.data;
      if (event.type === "memory" || event.type === "context" || event.type === "plan" || event.type === "sources" || event.type === "guardrail" || event.type === "observation" || event.type === "reflection" || event.type === "trace") {
        const source = Array.isArray(data.items) ? (data.items[0] as Record<string, unknown>) : undefined;
        timeline.value.push({ kind: event.type, label: event.type === "memory" ? "会话记忆" : event.type === "context" ? "上下文包" : event.type === "plan" ? "执行计划" : event.type === "sources" ? "知识依据" : event.type === "guardrail" ? "安全校验" : event.type === "trace" ? "执行 Trace" : event.type === "observation" ? "工具观察" : "结果校验", detail: String(source?.source ?? data.summary ?? data.goal ?? data.reason ?? data.status ?? `步骤：${String(data.steps ?? "")}`) });
      }
      if (event.type === "route") {
        timeline.value.push({
          kind: "route",
          label: String(data.route ?? ""),
          detail: `模式：${String(data.mode ?? "")}${data.reason ? ` · ${String(data.reason)}` : ""}`,
        });
        messages.value.push({ role: "assistant", content: "正在为你查询…", status: String(data.route ?? "") });
      }
      if (event.type === "tool_call") {
        timeline.value.push({
          kind: "tool_call",
          label: `${String(data.agent ?? "")} · ${String(data.tool ?? "")}`,
          detail: `参数：${toolArgsSummary(data.args)}`,
        });
      }
      if (event.type === "tool_result") {
        timeline.value.push({
          kind: "tool_result",
          label: `${String(data.agent ?? "")} · ${String(data.tool ?? "")}`,
          detail: `结果：${toolArgsSummary(data.result)}`,
        });
        // 从脱敏结果里提取订单信息用于侧栏（result 为 null 时不更新）
        const result = data.result as Record<string, unknown> | null;
        if (result && typeof result.order_id === "string") {
          emit("order", {
            id: String(result.order_id),
            product_name: String(result.product_name ?? ""),
            status: String(result.status ?? ""),
            delivered_on: result.delivered_on ? String(result.delivered_on) : undefined,
          });
        }
      }
      if (event.type === "fallback") {
        timeline.value.push({
          kind: "fallback",
          label: "切换本地流程",
          detail: String(data.reason ?? ""),
        });
      }
      if (event.type === "error") {
        timeline.value.push({
          kind: "error",
          label: "发生错误",
          detail: String(data.message ?? ""),
        });
        messages.value.push({ role: "assistant", content: String(data.message ?? "抱歉，暂时无法处理，请稍后重试。") });
      }
      if (event.type === "answer") messages.value.push({ role: "assistant", content: answerText(data) });
    }, sessionId);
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
    <div class="panel-footer">
      <AgentTimeline :entries="timeline" />
      <form class="composer" @submit.prevent="send">
        <input v-model="prompt" aria-label="咨询内容" placeholder="例如：订单 A1001 可以退吗？" />
        <button :disabled="isLoading">{{ isLoading ? "查询中" : "发送" }}</button>
      </form>
    </div>
  </section>
</template>

<style scoped>
.chat-panel{min-height:540px;background:#fff;border:1px solid #e6e8ee;border-radius:16px;display:flex;flex-direction:column;overflow:hidden}.messages{flex:1;padding:24px;display:flex;flex-direction:column;gap:14px}.message{white-space:pre-line;max-width:80%;padding:12px 15px;border-radius:14px;line-height:1.55}.assistant{background:#f1f5f9;color:#0f172a;align-self:flex-start}.user{background:#155e75;color:#fff;align-self:flex-end}.panel-footer{border-top:1px solid #e6e8ee}.composer{padding:14px;display:flex;gap:10px}.composer input{flex:1;border:1px solid #cbd5e1;border-radius:10px;padding:12px;font:inherit}.composer button{border:0;border-radius:10px;background:#155e75;color:#fff;padding:0 18px;font:inherit;font-weight:600}.composer button:disabled{opacity:.6}
</style>

<script setup lang="ts">
import type { TimelineEntry } from "../types";

defineProps<{ entries: TimelineEntry[] }>();

const KIND_LABEL: Record<string, string> = {
  memory: "记忆",
  context: "上下文",
  plan: "计划",
  sources: "知识依据",
  guardrail: "安全校验",
  route: "路由",
  tool_call: "工具调用",
  tool_result: "工具结果",
  observation: "观察",
  reflection: "反思校验",
  trace: "Trace",
  fallback: "回退",
  error: "错误",
};
</script>

<template>
  <section v-if="entries.length" class="agent-timeline" aria-label="Agent 时间线">
    <p class="timeline-title">Agent 时间线</p>
    <ol class="timeline-list">
      <li v-for="(entry, index) in entries" :key="index" :class="['timeline-item', entry.kind]">
        <span class="item-kind">{{ KIND_LABEL[entry.kind] ?? entry.kind }}</span>
        <span class="item-label">{{ entry.label }}</span>
        <span class="item-detail">{{ entry.detail }}</span>
      </li>
    </ol>
  </section>
</template>

<style scoped>
.agent-timeline{margin-top:16px;border:1px solid #e6e8ee;border-radius:12px;background:#f8fafc;padding:12px 16px}.timeline-title{font-size:12px;color:#64748b;margin:0 0 10px;text-transform:uppercase;letter-spacing:.08em}.timeline-list{list-style:none;margin:0;padding:0;display:flex;flex-direction:column;gap:8px}.timeline-item{display:flex;align-items:baseline;gap:8px;font-size:13px;line-height:1.4;flex-wrap:wrap}.item-kind{font-weight:700;color:#0f766e;flex:0 0 auto}.timeline-item.tool_call .item-kind{color:#b45309}.timeline-item.tool_result .item-kind{color:#6d28d9}.timeline-item.fallback .item-kind{color:#be123c}.timeline-item.error .item-kind{color:#be123c}.item-label{font-weight:600;color:#0f172a}.item-detail{color:#475569;word-break:break-all;max-width:100%}
</style>

<script setup lang="ts">
import type { OrderCard } from "../types";

defineProps<{ order: OrderCard | null }>();
</script>

<template>
  <aside v-if="order" class="order-sidebar" aria-label="当前订单">
    <p class="eyebrow">当前订单</p>
    <h2>{{ order.id }}</h2>
    <p class="product-name">{{ order.product_name }}</p>
    <dl>
      <div><dt>订单状态</dt><dd>{{ order.status }}</dd></div>
      <div v-if="order.delivered_on"><dt>签收日期</dt><dd>{{ order.delivered_on }}</dd></div>
      <div v-if="order.eligibility"><dt>售后资格</dt><dd class="eligibility">{{ order.eligibility }}</dd></div>
    </dl>
  </aside>
  <aside v-else class="order-sidebar empty" aria-label="当前订单">
    <p class="eyebrow">当前订单</p>
    <p>在对话中输入订单号，例如 A1001，即可查看订单信息。</p>
  </aside>
</template>

<style scoped>
.order-sidebar{background:#fff;border:1px solid #e6e8ee;border-radius:16px;padding:20px;box-shadow:0 10px 25px rgba(15,23,42,.05)}.eyebrow{font-size:12px;color:#64748b;margin:0 0 6px;text-transform:uppercase;letter-spacing:.08em}.order-sidebar h2{margin:0;color:#0f172a}.product-name{font-weight:600}.order-sidebar dl{margin:18px 0 0}.order-sidebar dl div{padding:12px 0;border-top:1px solid #eef0f4}.order-sidebar dt{font-size:12px;color:#64748b}.order-sidebar dd{margin:4px 0 0;color:#172554}.eligibility{color:#047857;font-weight:700}.empty{color:#64748b}
</style>

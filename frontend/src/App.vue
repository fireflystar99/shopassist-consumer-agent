<script setup lang="ts">
import { ref } from "vue";
import ChatPanel from "./components/ChatPanel.vue";
import OrderSidebar from "./components/OrderSidebar.vue";
import type { OrderCard } from "./types";

const selectedOrder = ref<OrderCard | null>(null);
</script>

<template>
  <main class="app-shell">
    <header><p class="brand">SHOPASSIST</p><h1>ShopAssist 售后助手</h1><p>查询订单、了解商品、判断售后资格。</p></header>
    <section class="workspace"><ChatPanel @order="selectedOrder = $event" /><OrderSidebar :order="selectedOrder" /></section>
  </main>
</template>

<style>
:root{font-family:Inter,"Microsoft YaHei",sans-serif;color:#0f172a;background:#f8fafc}.app-shell{max-width:1180px;margin:0 auto;padding:48px 24px}.brand{color:#0f766e;font-weight:800;letter-spacing:.14em;font-size:12px}.app-shell h1{font-size:36px;margin:8px 0}.app-shell header>p:last-child{color:#64748b}.workspace{display:grid;grid-template-columns:minmax(0,1fr) 300px;gap:24px;margin-top:32px}@media(max-width:768px){.app-shell{padding:28px 16px}.app-shell h1{font-size:28px}.workspace{display:flex;flex-direction:column}.workspace :deep(.order-sidebar){order:-1}}
</style>

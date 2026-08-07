import { mount } from "@vue/test-utils";
import AgentTimeline from "./AgentTimeline.vue";

it("展示记忆、计划与反思步骤", () => {
  const wrapper = mount(AgentTimeline, { props: { entries: [
    { kind: "memory", label: "会话记忆", detail: "当前订单：A1001" },
    { kind: "plan", label: "执行计划", detail: "售后" },
    { kind: "reflection", label: "结果校验", detail: "已校验" },
    { kind: "sources", label: "知识依据", detail: "售后服务规则 v1.0" },
    { kind: "guardrail", label: "安全校验", detail: "通过" },
  ] } });
  expect(wrapper.text()).toContain("记忆");
  expect(wrapper.text()).toContain("计划");
  expect(wrapper.text()).toContain("反思校验");
  expect(wrapper.text()).toContain("知识依据");
  expect(wrapper.text()).toContain("安全校验");
});

it("渲染路由与工具调用条目", () => {
  const wrapper = mount(AgentTimeline, {
    props: {
      entries: [
        { kind: "route", label: "after_sales", detail: "模式：demo · 售后关键词" },
        { kind: "tool_call", label: "after_sales · get_order_for_user", detail: "参数：{\"order_id\":\"A1001\"}" },
        { kind: "tool_result", label: "after_sales · get_order_for_user", detail: "结果：null" },
      ],
    },
  });

  expect(wrapper.text()).toContain("Agent 时间线");
  expect(wrapper.text()).toContain("路由");
  expect(wrapper.text()).toContain("工具调用");
  expect(wrapper.text()).toContain("after_sales · get_order_for_user");
});

it("渲染回退与错误条目", () => {
  const wrapper = mount(AgentTimeline, {
    props: {
      entries: [
        { kind: "fallback", label: "切换本地流程", detail: "模型调用失败" },
        { kind: "error", label: "发生错误", detail: "输入不合法" },
      ],
    },
  });

  expect(wrapper.text()).toContain("回退");
  expect(wrapper.text()).toContain("切换本地流程");
  expect(wrapper.text()).toContain("错误");
  expect(wrapper.text()).toContain("输入不合法");
});

it("无条目时不渲染", () => {
  const wrapper = mount(AgentTimeline, { props: { entries: [] } });
  expect(wrapper.find(".agent-timeline").exists()).toBe(false);
});

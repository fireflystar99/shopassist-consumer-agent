import { parseSseEvents } from "./chat";

it("按顺序解析 SSE 事件", () => {
  const events = parseSseEvents(`event: route
data: {"route":"after_sales","reason":"售后关键词","mode":"demo"}

event: tool_call
data: {"agent":"after_sales","tool":"get_order_for_user","args":{"order_id":"A1001"}}

event: tool_result
data: {"agent":"after_sales","tool":"get_order_for_user","result":null}

event: answer
data: {"text":"订单 A1001 符合退货条件"}

event: done
data: {}

`);
  expect(events.map((event) => event.type)).toEqual([
    "route",
    "tool_call",
    "tool_result",
    "answer",
    "done",
  ]);
  expect(events[0].data.route).toBe("after_sales");
  expect(events[0].data.mode).toBe("demo");
});

it("解析回退与错误事件", () => {
  const events = parseSseEvents(`event: fallback
data: {"mode":"demo","reason":"模型调用失败"}

event: error
data: {"message":"输入不合法"}

event: done
data: {}

`);
  expect(events.map((event) => event.type)).toEqual(["fallback", "error", "done"]);
});

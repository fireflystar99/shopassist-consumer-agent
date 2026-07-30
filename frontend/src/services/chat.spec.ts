import { parseSseEvents } from "./chat";

it("按顺序解析 SSE 事件", () => {
  const events = parseSseEvents(`event: route
data: {"specialist":"after_sales"}

event: done
data: {}

`);
  expect(events.map((event) => event.type)).toEqual(["route", "done"]);
});

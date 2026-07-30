import { mount } from "@vue/test-utils";
import App from "./App.vue";

it("展示中文客服标题", () => {
  expect(mount(App).get("h1").text()).toBe("ShopAssist 售后助手");
});

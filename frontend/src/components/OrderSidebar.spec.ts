import { mount } from "@vue/test-utils";
import OrderSidebar from "./OrderSidebar.vue";

it("展示所选订单和资格判断", () => {
  const wrapper = mount(OrderSidebar, { props: { order: { id: "A1001", product_name: "智能门锁 Pro", status: "已签收", eligibility: "符合退货条件" } } });
  expect(wrapper.text()).toContain("A1001");
  expect(wrapper.text()).toContain("符合退货条件");
});

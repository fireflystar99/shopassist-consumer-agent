# 面试级 PydanticAI 多智能体客服设计

## 目标

将现有消费者自助售后 MVP 补全为可在技术面试中演示的多智能体项目。项目应展示 PydanticAI 的结构化输出、工具调用、Agent 编排、FastAPI SSE 流式传输与 Vue 3 可视化，同时保持可离线演示。

## 范围与边界

- 面向消费者的商品咨询、订单查询与售后资格判断。
- 只读演示数据：不创建退款、退货、工单或任何外部写操作。
- 主路径使用 DeepSeek 的 OpenAI 兼容接口；未配置 Key、网络错误或模型调用失败时使用本地确定性流程。
- 本轮不实现真实登录、数据库、订单系统、工单系统、部署和监控。

## 架构

```text
Vue 3 聊天工作台
  -> FastAPI /api/chat/stream
  -> Supervisor Agent
  -> Order Agent | Product Agent | AfterSales Agent
  -> Answer Composer
  -> SSE: route, tool_call, tool_result, answer, done
```

### Agent 职责

1. `Supervisor Agent` 输出 `AgentRoute`。它只选择 `order`、`product`、`after_sales` 或 `clarify`，并在订单类问题缺失订单号时提出澄清请求。
2. `Order Agent` 只可调用当前用户的订单查询工具，返回订单状态和配送信息。
3. `Product Agent` 只可调用商品查询工具，返回演示商品的参数或说明。
4. `AfterSales Agent` 只可调用当前用户订单查询和售后资格规则工具，返回 `AfterSalesDecision`。它不拥有任何创建退款、退货或工单的工具。
5. `Answer Composer` 把路由和专家的结构化结果转换为中文面向消费者的答复，不自行编造订单信息或资格结论。

所有 Agent 输出都用 Pydantic 模型约束。模型输出验证失败、超时或供应商错误时，服务返回可展示的安全错误或切换到本地确定性流程。

## 模型与配置

通过环境变量配置 OpenAI 兼容供应商：

```dotenv
OPENAI_BASE_URL=https://api.deepseek.com
OPENAI_API_KEY=your_key
OPENAI_MODEL=deepseek-chat
```

应用启动时创建一个模型运行时适配器。若这三个变量之一缺失，适配器选择本地确定性实现并在 SSE 元数据中标记 `mode=demo`；真实模型成功运行时标记 `mode=llm`。密钥不写入 README、Git、前端或 SSE 事件。

## 工具与数据安全

- `get_order_for_user(user_id, order_id)` 是唯一订单读取入口；订单不存在与订单不属于当前用户都返回同一安全结果。
- `get_product_by_name(query)` 只查询内置商品数据。
- `evaluate_after_sales(order)` 仅根据演示订单签收时间输出资格、理由和下一步。
- 每个专家只接收本职责所需的工具。监督者与回答 Agent 没有订单数据读取权限。

## SSE 契约

服务端按顺序发送：

1. `route`：`route`、`reason`、`mode`。
2. `tool_call`：`agent`、`tool`、安全的参数摘要。
3. `tool_result`：`agent`、`tool`、已脱敏结果。
4. `answer`：`text`、可选的 `decision`。
5. `done`：会话结束标记。

当发生可恢复模型故障时，发送 `fallback` 事件后继续通过本地流程完成响应。不可恢复的输入错误发送 `error` 后再发送 `done`。

## 前端体验

- 对话区渲染最终答案和加载状态。
- Agent 时间线渲染路由、工具调用、工具结果、回退和错误，不展示密钥或其他用户数据。
- 订单侧栏仅显示当前演示用户拥有的订单；未查询到订单时显示安全的空状态。
- 开发服务器默认固定为 `127.0.0.1:8081`，避免本机保留的 5173 端口；后端 CORS 只允许列出的本地开发来源。

## 测试与验证

- 后端单元测试覆盖：路由结构化结果、专家工具权限、无订单与越权订单、资格规则、模型故障回退和完整 SSE 事件顺序。
- 前端测试覆盖：事件解析、Agent 时间线、最终回答、回退提示和错误提示。
- 默认测试使用本地确定性运行时，不需要网络或 API Key。
- 可选冒烟命令在检测到三个模型环境变量后调用一次真实模型；它不进入默认测试命令。

## 面试演示脚本

1. 展示架构图和各 Agent 的职责边界。
2. 配置 DeepSeek 后发送“`A1001 可以退吗？`”，展示路由、订单工具、资格工具和最终答复。
3. 发送商品问题与订单问题，展示不同专家和工具权限。
4. 清除模型环境变量或模拟模型异常，展示 `fallback` 事件与仍可完成的本地演示。
5. 说明为何用 PydanticAI：类型化输出和工具契约；说明它与 LangChain/LangGraph 的关系：前者偏模型/Agent 类型安全，后者更擅长通用组件与显式图工作流。

## 验收标准

- 配置 DeepSeek 后，聊天请求实际调用 PydanticAI Agent 并由监督者选择专家。
- 无 Key 或模型失败后，同一请求能通过本地流程得到安全答复。
- 页面清晰展示多 Agent 路由和工具调用过程。
- `python -m pytest -q`、`npm run test -- --run` 与 `npm run build` 都通过。
- README 说明 DeepSeek 配置、启动、演示脚本和面试讲解要点。

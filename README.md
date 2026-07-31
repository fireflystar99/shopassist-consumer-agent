# ShopAssist 消费者自助客服（面试级多智能体）

一个面向电商消费者的演示项目，使用 **PydanticAI + FastAPI + Vue 3** 实现多智能体客服编排：监督者路由、专家工具调用、结构化输出、SSE 流式推送与前端 Agent 时间线可视化。

## 架构

```text
Vue 3 聊天工作台（127.0.0.1:8081）
  -> FastAPI /api/chat/stream（127.0.0.1:9000）
  -> Supervisor Agent（输出 AgentRoute，选择专家）
  -> Order Agent | Product Agent | AfterSales Agent（各带职责内工具）
  -> Answer Composer（把结构化结果转换为中文答复）
  -> SSE: route -> tool_call -> tool_result -> answer -> done
```

### Agent 职责边界

| Agent | 可调用工具 | 输出 |
| --- | --- | --- |
| Supervisor | 无（纯路由） | `AgentRoute`（specialist + reason） |
| Order | `get_order_for_user` | `OrderAnswer` |
| Product | `get_product_by_name` | `ProductAnswer` |
| AfterSales | `get_order_for_user`、`evaluate_after_sales` | `AfterSalesDecision` |

所有专家只拿到职责所需的工具，不注册任何退款、退货或建单工具。所有订单读取都经过 `get_order_for_user`，订单不存在与越权返回同一安全结果。

### 双模式运行

- **LLM 模式**：配置 DeepSeek（OpenAI 兼容接口）后，Supervisor 与专家都由真实模型驱动，专家工具由模型选择并真实执行。
- **Demo 模式**：未配置 Key 或模型调用失败时，通过本地 `FunctionModel` 复现完整的“路由 → 工具调用 → 结构化输出”链路，SSE 标记 `mode=demo`，可离线演示与测试。

## 配置 DeepSeek

在 `backend/.env`（或环境变量）中配置：

```dotenv
OPENAI_BASE_URL=https://api.deepseek.com
OPENAI_API_KEY=your_key_here
OPENAI_MODEL=deepseek-chat
```

缺少任一变量时自动进入 Demo 模式。密钥不会写入 README、Git、前端或 SSE 事件。

## 启动

需要 Python 3.11+ 与 Node.js 20+。

```powershell
# 后端
cd backend
python -m pip install -e ".[dev]"
python -m uvicorn app.main:app --host 127.0.0.1 --port 9000 --reload

# 前端（新终端）
cd frontend
npm install
npm run dev
```

浏览器打开 <http://127.0.0.1:8081>。健康检查：<http://127.0.0.1:9000/health>。

## 演示脚本

1. 配置 DeepSeek 后发送 `A1001 可以退吗？`，时间线展示路由、订单工具、资格工具与最终答复。
2. 发送 `智能门锁 Pro 有什么功能？`，观察 Product Agent 的商品查询工具。
3. 发送 `订单 A1002 到哪里了？`，观察 Order Agent 的订单查询工具。
4. 清除模型环境变量或模拟模型异常，观察 `fallback` 事件与本地流程完成响应。
5. 对照代码讲解：为何用 PydanticAI（类型化输出与工具契约），它与 LangChain/LangGraph 的关系（前者偏模型/Agent 类型安全，后者更擅长通用组件与显式图工作流）。

## 验证

```powershell
cd backend
python -m pytest -q          # 默认用 Demo 模式，无需网络或 Key

cd ..\frontend
npm run test -- --run
npm run build
```

可选冒烟：配置好三个环境变量后 `cd backend && python smoke.py` 会调用一次真实模型；它不进入默认测试命令。

## 说明

本项目只做商品咨询、订单查询与售后资格判断，不会创建退款、退货、工单或任何外部写操作。接入真实系统前，应补充登录鉴权、订单所有权校验、操作审批、幂等键与审计日志。

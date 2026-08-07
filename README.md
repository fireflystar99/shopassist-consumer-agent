# ShopAssist 消费者自助客服（面试级多智能体）

一个面向电商消费者的演示项目，使用 **PydanticAI + FastAPI + Vue 3** 实现可观察的多智能体客服编排：会话记忆、上下文管理、任务拆解、受控工具调用、轻量知识检索、回答护栏与 SSE 时间线。

## 架构

```text
Vue 3 聊天工作台（127.0.0.1:8081）
  -> FastAPI /api/chat/stream（127.0.0.1:9000）
  -> Context Manager（按专家裁剪会话事实与最近历史）
  -> Supervisor / Task Planner（拆解并路由子任务）
  -> Order Agent | Product Agent | AfterSales Agent（各带职责内工具）
  -> Knowledge + Guardrail（来源展示与高风险承诺校验）
  -> Answer Composer（把结构化结果转换为中文答复）
  -> SSE: memory -> plan -> route -> context -> tool_call -> observation -> reflection -> trace -> done
```

### Agent 职责边界

| Agent | 可调用工具 | 输出 |
| --- | --- | --- |
| Supervisor | 无（纯路由） | `AgentRoute`（specialist + reason） |
| Order | `get_order_for_user` | `OrderAnswer` |
| Product | `get_product_by_name` | `ProductAnswer` |
| AfterSales | `get_order_for_user`、`evaluate_after_sales` | `AfterSalesDecision` |

所有专家只拿到职责所需的工具，不注册任何退款、退货或建单工具。所有订单读取都经过 `get_order_for_user`，订单不存在与越权返回同一安全结果。

### 上下文管理与 ReAct

- **证据记忆**：只记录已确认订单与已查询商品；用户的自由文本不会直接写成事实。
- **相关性裁剪**：订单/售后专家只获得订单事实，商品专家只获得商品事实；最近历史按轮次和字符预算截断。
- **受控循环**：每个任务以“计划 - 工具调用 - Observation - Reflection”呈现，含最大步数和 Trace，避免无进展循环。
- **复合任务**：如“商品功能 + 订单售后”会拆成多个专家任务，再汇总输出。

### 知识与安全护栏

商品与售后问题会命中内置知识条目并通过 `sources` 事件展示来源。最终答复会检查未经确认的退款、打款、退货等写操作承诺；护栏结果同样以 SSE 事件呈现。该项目不执行任何外部写操作。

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

1. 发送 `订单 A1001 到哪里了？`，再发送 `那它可以退吗？`，观察会话记忆、上下文包与售后任务复用订单号。
2. 发送 `智能门锁 Pro 有什么功能，同时订单 A1001 可以退吗？`，观察任务拆解与多个专家协作。
3. 发送 `智能门锁 Pro 有什么功能？`，观察知识依据、安全校验与最终答复。
4. 清除模型环境变量或模拟模型异常，观察 `fallback` 事件与本地流程完成响应。

## 评测

运行 `python scripts/evaluate.py` 可执行 10 条确定性对照场景。当前评测将无记忆单路由作为基线，与记忆、编排和护栏增强流程对比：

| 指标 | 基线 | 增强版 |
| --- | ---: | ---: |
| 多轮任务完成率 | 0.0% | 75.0% |
| 复合意图覆盖率 | 50.0% | 83.3% |
| 高风险写操作承诺拦截率 | 0.0% | 66.7% |

这些是项目内置的演示评测数据，不代表生产环境指标。未覆盖的物流追问、非支持型复合诉求与部分写操作措辞会保留为后续优化项。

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

本项目只做商品咨询、订单查询与售后资格判断，不会创建退款、退货、工单或任何外部写操作。当前记忆、知识库与 Trace 为进程内演示实现，重启后不会持久化；接入真实系统前，应补充登录鉴权、订单所有权校验、操作审批、幂等键、持久化存储与审计日志。

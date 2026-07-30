# ShopAssist 消费者自助客服

一个面向电商消费者的演示项目，使用 **PydanticAI + FastAPI + Vue 3** 实现商品咨询、订单查询与售后资格判断。

## 功能

- 中文聊天工作台：桌面端为“对话 + 订单侧栏”布局，移动端自动折叠。
- 订单查询：内置演示订单，且只能读取当前演示用户自己的订单。
- 商品咨询：介绍内置的“智能门锁 Pro”。
- 售后判断：根据订单签收日期和七天退货规则返回结构化结论与下一步指引。
- 流式体验：后端按 `route`、`tool_result`、`answer`、`done` 事件推送 SSE。
- PydanticAI：定义分诊与售后 Agent 的类型安全输出契约；未配置模型密钥时，项目使用本地确定性实现，可直接演示和测试。

> 本 MVP 只提供资格判断与引导，不会创建工单、退款、退货或调用任何外部写入接口。

## 演示数据

- 演示用户：`u-001`
- 可查询订单：`A1001`（已签收 3 天，符合退货条件）
- 试试输入：`订单 A1001 可以退吗？`

## 启动后端

需要 Python 3.11+：

```powershell
cd backend
python -m pip install -e ".[dev]"
python -m uvicorn app.main:app --host 127.0.0.1 --port 9000 --reload
```

健康检查地址：<http://127.0.0.1:9000/health>

## 启动前端

需要 Node.js 20+：

```powershell
cd frontend
npm install
npm run dev
```

浏览器打开 Vite 输出的地址，通常是 <http://localhost:5173>。

## 验证

```powershell
cd backend
python -m pytest -q

cd ..\frontend
npm run test -- --run
npm run build
```

## 后续扩展

接入真实电商系统前，应补充登录鉴权、订单所有权校验、操作审批、幂等键、审计日志与人工客服工单集成。任何退款或建单工具都应要求用户确认或人工审批。

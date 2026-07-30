# ShopAssist Consumer MVP Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build a locally runnable consumer e-commerce self-service assistant that uses PydanticAI, FastAPI, and Vue 3 to answer product questions, securely query demonstration orders, and provide after-sales eligibility guidance.

**Architecture:** The FastAPI backend owns deterministic demonstration data, ownership checks, typed PydanticAI agents, and SSE event streaming. The Vue 3 client renders a conversation alongside the currently selected order on desktop and in-stream on small screens. A deterministic responder keeps all test and demo flows runnable without an LLM API key; an optional PydanticAI adapter is used only when a model is configured.

**Tech Stack:** Python 3.12, FastAPI, PydanticAI, Pydantic v2, pytest, Vue 3, TypeScript, Vite, Vitest, Vue Test Utils.

---

## File Structure

- `backend/app/domain/models.py` — typed users, orders, products, policies, and customer-facing agent outputs.
- `backend/app/data/demo_repository.py` — fixed demonstration data and ownership-safe read operations.
- `backend/app/services/eligibility.py` — deterministic after-sales rule evaluator.
- `backend/app/agents/support.py` — triage and specialist PydanticAI definitions plus local fallback.
- `backend/app/api/chat.py` — SSE endpoint and event encoding.
- `backend/app/main.py` — FastAPI composition and CORS setup.
- `backend/tests/` — backend behavior tests.
- `frontend/src/` — Vue application, API client, chat view, and order sidebar.
- `frontend/src/**/*.spec.ts` — Vitest component and stream tests.

### Task 0: Initialize the isolated project repository

**Files:**
- Create: `.git/`

- [ ] **Step 1: Verify the target has no repository**

Run: `git rev-parse --is-inside-work-tree`

Expected: a non-zero exit status because the new project folder has no Git metadata.

- [ ] **Step 2: Initialize Git metadata**

```bash
git init
git branch -M main
```

- [ ] **Step 3: Verify the repository exists**

Run: `git rev-parse --is-inside-work-tree`

Expected: `true`.

### Task 1: Bootstrap the backend package and a failing health test

**Files:**
- Create: `backend/pyproject.toml`
- Create: `backend/app/__init__.py`
- Create: `backend/app/main.py`
- Create: `backend/tests/test_health.py`

- [ ] **Step 1: Write the failing test**

```python
from fastapi.testclient import TestClient

from app.main import app


def test_health_reports_ready() -> None:
    response = TestClient(app).get('/health')
    assert response.status_code == 200
    assert response.json() == {'status': 'ready'}
```

- [ ] **Step 2: Run test to verify it fails**

Run: `cd backend && python -m pytest tests/test_health.py -q`

Expected: FAIL because `app.main` does not yet exist.

- [ ] **Step 3: Write minimal implementation**

```python
from fastapi import FastAPI

app = FastAPI(title='ShopAssist Consumer API')


@app.get('/health')
async def health() -> dict[str, str]:
    return {'status': 'ready'}
```

Declare `fastapi`, `uvicorn[standard]`, `pydantic-ai`, and `pytest` in `backend/pyproject.toml`.

- [ ] **Step 4: Run test to verify it passes**

Run: `cd backend && python -m pytest tests/test_health.py -q`

Expected: PASS.

- [ ] **Step 5: Commit**

```bash
git add backend
git commit -m "chore: bootstrap ShopAssist backend"
```

### Task 2: Model demonstration orders and enforce ownership

**Files:**
- Create: `backend/app/domain/__init__.py`
- Create: `backend/app/domain/models.py`
- Create: `backend/app/data/__init__.py`
- Create: `backend/app/data/demo_repository.py`
- Create: `backend/tests/test_demo_repository.py`

- [ ] **Step 1: Write the failing test**

```python
from app.data.demo_repository import DemoRepository


def test_order_is_returned_only_to_its_owner() -> None:
    repository = DemoRepository()
    assert repository.get_order_for_user('u-001', 'A1001').id == 'A1001'
    assert repository.get_order_for_user('u-002', 'A1001') is None
```

- [ ] **Step 2: Run test to verify it fails**

Run: `cd backend && python -m pytest tests/test_demo_repository.py -q`

Expected: FAIL because `DemoRepository` is missing.

- [ ] **Step 3: Write minimal implementation**

```python
class DemoRepository:
    def get_order_for_user(self, user_id: str, order_id: str) -> Order | None:
        order = self._orders.get(order_id)
        return order if order and order.user_id == user_id else None
```

Define `Order`, `Product`, and `AfterSalesPolicy` as Pydantic models. Seed user `u-001` with order `A1001`, a smart-lock product, a delivered date three days ago, and a seven-day return policy.

- [ ] **Step 4: Run test to verify it passes**

Run: `cd backend && python -m pytest tests/test_demo_repository.py -q`

Expected: PASS.

- [ ] **Step 5: Commit**

```bash
git add backend
git commit -m "feat: add ownership-safe demo commerce data"
```

### Task 3: Implement typed after-sales eligibility rules

**Files:**
- Create: `backend/app/services/__init__.py`
- Create: `backend/app/services/eligibility.py`
- Create: `backend/tests/test_eligibility.py`

- [ ] **Step 1: Write the failing test**

```python
from app.data.demo_repository import DemoRepository
from app.services.eligibility import evaluate_eligibility


def test_delivered_order_within_return_window_gets_return_guidance() -> None:
    order = DemoRepository().get_order_for_user('u-001', 'A1001')
    result = evaluate_eligibility(order)
    assert result.eligible is True
    assert result.action == 'return_guidance'
    assert result.order_id == 'A1001'
```

- [ ] **Step 2: Run test to verify it fails**

Run: `cd backend && python -m pytest tests/test_eligibility.py -q`

Expected: FAIL because `evaluate_eligibility` is missing.

- [ ] **Step 3: Write minimal implementation**

```python
class AfterSalesDecision(BaseModel):
    order_id: str
    eligible: bool
    action: Literal['return_guidance', 'exchange_guidance', 'manual_consultation', 'not_eligible']
    reason: str
    next_steps: list[str]


def evaluate_eligibility(order: Order | None) -> AfterSalesDecision:
    if order is None:
        return AfterSalesDecision(order_id='', eligible=False, action='manual_consultation', reason='订单不存在或不属于当前用户。', next_steps=[])
    return AfterSalesDecision(order_id=order.id, eligible=True, action='return_guidance', reason='订单签收未超过七天。', next_steps=['确认商品保持完整', '联系人工客服提交售后申请'])
```

Add separate tests for an unknown order and an order outside the return window.

- [ ] **Step 4: Run test to verify it passes**

Run: `cd backend && python -m pytest tests/test_eligibility.py -q`

Expected: PASS.

- [ ] **Step 5: Commit**

```bash
git add backend
git commit -m "feat: add typed after-sales eligibility decisions"
```

### Task 4: Add deterministic triage and PydanticAI specialist contracts

**Files:**
- Create: `backend/app/agents/__init__.py`
- Create: `backend/app/agents/support.py`
- Create: `backend/tests/test_support_agents.py`

- [ ] **Step 1: Write the failing test**

```python
from app.agents.support import LocalSupportService


def test_return_question_routes_to_after_sales_agent() -> None:
    event = LocalSupportService().route('订单 A1001 可以退吗？')
    assert event.specialist == 'after_sales'
```

- [ ] **Step 2: Run test to verify it fails**

Run: `cd backend && python -m pytest tests/test_support_agents.py -q`

Expected: FAIL because `LocalSupportService` is missing.

- [ ] **Step 3: Write minimal implementation**

```python
class RouteResult(BaseModel):
    specialist: Literal['order', 'product', 'after_sales', 'clarify']


class LocalSupportService:
    def route(self, message: str) -> RouteResult:
        if any(token in message for token in ('退', '换', '售后')):
            return RouteResult(specialist='after_sales')
        return RouteResult(specialist='clarify')
```

Define equivalent PydanticAI `Agent` contracts with `RouteResult` and `AfterSalesDecision` output types. Select the local service whenever no model name/API key is configured; do not make network calls in tests.

- [ ] **Step 4: Run test to verify it passes**

Run: `cd backend && python -m pytest tests/test_support_agents.py -q`

Expected: PASS.

- [ ] **Step 5: Commit**

```bash
git add backend
git commit -m "feat: add support agent routing contracts"
```

### Task 5: Expose the support flow over a safe SSE API

**Files:**
- Create: `backend/app/api/__init__.py`
- Create: `backend/app/api/chat.py`
- Modify: `backend/app/main.py`
- Create: `backend/tests/test_chat_api.py`

- [ ] **Step 1: Write the failing test**

```python
from fastapi.testclient import TestClient

from app.main import app


def test_chat_stream_emits_route_tool_answer_and_done() -> None:
    response = TestClient(app).post('/api/chat/stream', json={'user_id': 'u-001', 'message': '订单 A1001 可以退吗？'})
    assert response.status_code == 200
    body = response.text
    assert 'event: route' in body
    assert 'event: tool_result' in body
    assert 'event: answer' in body
    assert 'event: done' in body
```

- [ ] **Step 2: Run test to verify it fails**

Run: `cd backend && python -m pytest tests/test_chat_api.py -q`

Expected: FAIL with a 404 response because the endpoint is missing.

- [ ] **Step 3: Write minimal implementation**

```python
async def event_stream(request: ChatRequest):
    yield 'event: route\\ndata: {"specialist":"after_sales"}\\n\\n'
    yield 'event: tool_result\\ndata: {"order_id":"A1001"}\\n\\n'
    yield f'event: answer\\ndata: {decision.model_dump_json()}\\n\\n'
    yield 'event: done\\ndata: {}\\n\\n'
```

Validate `user_id` and `message` with a request model. Route every order lookup through `DemoRepository.get_order_for_user`; return the same safe result for absent and unauthorized orders.

- [ ] **Step 4: Run test to verify it passes**

Run: `cd backend && python -m pytest tests/test_chat_api.py -q`

Expected: PASS.

- [ ] **Step 5: Commit**

```bash
git add backend
git commit -m "feat: stream consumer support decisions"
```

### Task 6: Scaffold the Vue 3 application and prove the shell renders

**Files:**
- Create: `frontend/package.json`
- Create: `frontend/vite.config.ts`
- Create: `frontend/src/main.ts`
- Create: `frontend/src/App.vue`
- Create: `frontend/src/App.spec.ts`

- [ ] **Step 1: Write the failing test**

```ts
import { mount } from '@vue/test-utils'
import App from './App.vue'

it('renders the ShopAssist support heading', () => {
  expect(mount(App).get('h1').text()).toBe('ShopAssist 售后助手')
})
```

- [ ] **Step 2: Run test to verify it fails**

Run: `cd frontend && npm run test -- --run src/App.spec.ts`

Expected: FAIL because the Vue application files are missing.

- [ ] **Step 3: Write minimal implementation**

```vue
<template>
  <main><h1>ShopAssist 售后助手</h1></main>
</template>
```

Configure Vite, TypeScript, Vitest, and Vue Test Utils in `package.json`.

- [ ] **Step 4: Run test to verify it passes**

Run: `cd frontend && npm run test -- --run src/App.spec.ts`

Expected: PASS.

- [ ] **Step 5: Commit**

```bash
git add frontend
git commit -m "chore: scaffold Vue consumer workspace"
```

### Task 7: Build the chat-plus-order-sidebar workspace

**Files:**
- Create: `frontend/src/components/ChatPanel.vue`
- Create: `frontend/src/components/OrderSidebar.vue`
- Create: `frontend/src/types.ts`
- Modify: `frontend/src/App.vue`
- Create: `frontend/src/components/OrderSidebar.spec.ts`

- [ ] **Step 1: Write the failing test**

```ts
import { mount } from '@vue/test-utils'
import OrderSidebar from './OrderSidebar.vue'

it('shows the selected order and eligibility status', () => {
  const wrapper = mount(OrderSidebar, { props: { order: { id: 'A1001', product_name: '智能门锁 Pro', status: '已签收', eligibility: '符合退货条件' } } })
  expect(wrapper.text()).toContain('A1001')
  expect(wrapper.text()).toContain('符合退货条件')
})
```

- [ ] **Step 2: Run test to verify it fails**

Run: `cd frontend && npm run test -- --run src/components/OrderSidebar.spec.ts`

Expected: FAIL because `OrderSidebar.vue` is missing.

- [ ] **Step 3: Write minimal implementation**

```vue
<template>
  <aside v-if="order" aria-label="当前订单">
    <h2>订单 {{ order.id }}</h2>
    <p>{{ order.product_name }}</p>
    <p>{{ order.status }}</p>
    <strong>{{ order.eligibility }}</strong>
  </aside>
</template>
```

Use CSS grid for a chat main column and sidebar on desktop. At `max-width: 768px`, render the order component beneath the associated answer instead of as a persistent sidebar.

- [ ] **Step 4: Run test to verify it passes**

Run: `cd frontend && npm run test -- --run src/components/OrderSidebar.spec.ts`

Expected: PASS.

- [ ] **Step 5: Commit**

```bash
git add frontend
git commit -m "feat: add consumer chat and order workspace"
```

### Task 8: Consume SSE events in Vue and render the answer incrementally

**Files:**
- Create: `frontend/src/services/chat.ts`
- Modify: `frontend/src/components/ChatPanel.vue`
- Create: `frontend/src/services/chat.spec.ts`

- [ ] **Step 1: Write the failing test**

```ts
import { parseSseEvents } from './chat'

it('parses ordered SSE event types', () => {
  const events = parseSseEvents('event: route\\ndata: {"specialist":"after_sales"}\\n\\nevent: done\\ndata: {}\\n\\n')
  expect(events.map((event) => event.type)).toEqual(['route', 'done'])
})
```

- [ ] **Step 2: Run test to verify it fails**

Run: `cd frontend && npm run test -- --run src/services/chat.spec.ts`

Expected: FAIL because `parseSseEvents` is missing.

- [ ] **Step 3: Write minimal implementation**

```ts
export function parseSseEvents(source: string): ChatEvent[] {
  return source.trim().split('\\n\\n').map((block) => {
    const [eventLine, dataLine] = block.split('\\n')
    return { type: eventLine.replace('event: ', ''), data: JSON.parse(dataLine.replace('data: ', '')) }
  })
}
```

Implement `streamChat` with `fetch`, `ReadableStream` decoding, and this parser. In `ChatPanel.vue`, show route progress, append the final answer, and update the selected order from `tool_result` without rendering internal model prompts or raw tool details.

- [ ] **Step 4: Run test to verify it passes**

Run: `cd frontend && npm run test -- --run src/services/chat.spec.ts`

Expected: PASS.

- [ ] **Step 5: Commit**

```bash
git add frontend
git commit -m "feat: render streamed support responses"
```

### Task 9: Add run documentation and execute full verification

**Files:**
- Create: `README.md`
- Create: `.gitignore`

- [ ] **Step 1: Write the failing verification expectation**

```text
The README must document a no-key local demo and an optional PydanticAI provider configuration.
```

- [ ] **Step 2: Run checks to verify documentation is absent**

Run: `Test-Path README.md`

Expected: `False`.

- [ ] **Step 3: Write minimal implementation**

Document exact backend and frontend installation commands, the local demo URL, sample prompt `订单 A1001 可以退吗？`, and the rule that the MVP never creates tickets or refunds. Ignore `.venv/`, `node_modules/`, `.env`, coverage outputs, and local runtime files.

- [ ] **Step 4: Run full verification**

Run: `cd backend && python -m pytest -q`

Expected: PASS.

Run: `cd frontend && npm run test -- --run`

Expected: PASS.

Run: `cd frontend && npm run build`

Expected: production build completes without errors.

- [ ] **Step 5: Commit**

```bash
git add README.md .gitignore
git commit -m "docs: add ShopAssist local run guide"
```

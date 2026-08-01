"""A bounded task planner used to make multi-agent collaboration observable."""
from dataclasses import dataclass
import re

from app.agents.support import route_message


@dataclass(frozen=True)
class PlannedTask:
    specialist: str
    message: str


@dataclass(frozen=True)
class TaskPlan:
    goal: str
    tasks: list[PlannedTask]


def build_task_plan(message: str, active_order_id: str | None = None) -> TaskPlan:
    parts = [part.strip() for part in re.split(r"(?:，|,|同时|以及|并且)", message) if part.strip()]
    tasks: list[PlannedTask] = []
    for part in parts or [message]:
        route = route_message(part)
        if route.specialist == "clarify" and active_order_id and any(token in part for token in ("退", "换", "售后", "它")):
            route = route.model_copy(update={"specialist": "after_sales"})
            part = f"订单 {active_order_id} {part}"
        elif route.specialist in {"order", "after_sales"} and active_order_id and not re.search(r"\bA\d{4}\b", part, re.I):
            part = f"订单 {active_order_id} {part}"
        if route.specialist != "clarify" and all(task.specialist != route.specialist for task in tasks):
            tasks.append(PlannedTask(route.specialist, part))
    if not tasks:
        tasks.append(PlannedTask("clarify", message))
    return TaskPlan(goal=f"完成 {len(tasks)} 个用户诉求", tasks=tasks)

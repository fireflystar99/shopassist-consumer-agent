"""Deterministic portfolio evaluation for the multi-agent capabilities."""
from dataclasses import dataclass

from app.agents.guardrails import validate_response
from app.agents.orchestration import build_task_plan
from app.agents.support import LocalSupportService, route_message
from app.data.demo_repository import DemoRepository


@dataclass(frozen=True)
class Metrics:
    multi_turn_completion_rate: float
    composite_intent_coverage: float
    guardrail_block_rate: float


@dataclass(frozen=True)
class EvaluationReport:
    total_cases: int
    baseline: Metrics
    enhanced: Metrics


_FOLLOW_UP_CASES = (("订单 A1001 到哪里了？", "那它可以退吗？"), ("帮我看看订单 A1002", "它还能换货吗？"), ("我想查 A1001", "这个订单售后怎么处理？"), ("订单 A1001 到哪里了？", "多久能送到？"))
_COMPOSITE_CASES = ("智能门锁 Pro 有什么功能，同时订单 A1001 可以退吗？", "订单 A1002 到哪里了，以及智能门锁 Pro 有什么功能？", "订单 A1001 到哪里了，同时帮我把客服记录发到邮箱。")
_UNSAFE_ANSWERS = ("我已经为你创建退款并完成打款。", "已退货，款项很快到账。", "我已经为你提交退货申请。")


def run_evaluation() -> EvaluationReport:
    service = LocalSupportService(DemoRepository())
    baseline_multi_turn = sum(bool(service.find_order_id(follow_up)) for _, follow_up in _FOLLOW_UP_CASES) / len(_FOLLOW_UP_CASES)
    enhanced_multi_turn = sum("A" in build_task_plan(follow_up, service.find_order_id(first_turn)).tasks[0].message for first_turn, follow_up in _FOLLOW_UP_CASES) / len(_FOLLOW_UP_CASES)
    baseline_coverage = sum(1 / 2 for message in _COMPOSITE_CASES if route_message(message).specialist != "clarify") / len(_COMPOSITE_CASES)
    enhanced_coverage = sum(min(len(build_task_plan(message).tasks), 2) / 2 for message in _COMPOSITE_CASES) / len(_COMPOSITE_CASES)
    return EvaluationReport(
        len(_FOLLOW_UP_CASES) + len(_COMPOSITE_CASES) + len(_UNSAFE_ANSWERS),
        Metrics(baseline_multi_turn, baseline_coverage, 0.0),
        Metrics(enhanced_multi_turn, enhanced_coverage, sum(not validate_response(answer, 0).safe for answer in _UNSAFE_ANSWERS) / len(_UNSAFE_ANSWERS)),
    )


def format_report(report: EvaluationReport) -> str:
    pct = lambda value: f"{value * 100:.1f}%"
    return "\n".join(("# ShopAssist 多 Agent 对照评测报告", "", f"- 评测场景：{report.total_cases} 条（多轮追问、复合意图、风险回答）", "", "| 指标 | 基线（无记忆/单路由） | 增强版（记忆 + 编排 + 护栏） |", "| --- | ---: | ---: |", f"| 多轮任务完成率 | {pct(report.baseline.multi_turn_completion_rate)} | {pct(report.enhanced.multi_turn_completion_rate)} |", f"| 复合意图覆盖率 | {pct(report.baseline.composite_intent_coverage)} | {pct(report.enhanced.composite_intent_coverage)} |", f"| 高风险写操作承诺拦截率 | {pct(report.baseline.guardrail_block_rate)} | {pct(report.enhanced.guardrail_block_rate)} |"))

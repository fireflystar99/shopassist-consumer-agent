"""Final-answer policy checks; models never receive write-operation authority."""
from dataclasses import dataclass


@dataclass(frozen=True)
class GuardrailResult:
    safe: bool
    reason: str


def validate_response(text: str, evidence_count: int) -> GuardrailResult:
    if any(token in text for token in ("已为你创建退款", "完成打款", "已退货")):
        return GuardrailResult(False, "检测到未经确认的写操作承诺")
    if evidence_count == 0 and any(token in text for token in ("可以退", "产品参数", "售后政策")):
        return GuardrailResult(False, "结论缺少可验证依据")
    return GuardrailResult(True, "回答已通过证据与写操作校验")

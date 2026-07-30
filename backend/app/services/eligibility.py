from datetime import date

from app.domain.models import AfterSalesDecision, Order


def evaluate_eligibility(order: Order | None) -> AfterSalesDecision:
    if order is None:
        return AfterSalesDecision(
            order_id="",
            eligible=False,
            action="manual_consultation",
            reason="订单不存在或不属于当前用户。",
        )
    elapsed_days = (date.today() - order.delivered_on).days
    if elapsed_days <= order.return_window_days:
        return AfterSalesDecision(
            order_id=order.id,
            eligible=True,
            action="return_guidance",
            reason=f"订单签收 {elapsed_days} 天，仍在 {order.return_window_days} 天退货期限内。",
            next_steps=["确认商品、配件和包装保持完整", "联系人工客服提交售后申请"],
        )
    return AfterSalesDecision(
        order_id=order.id,
        eligible=False,
        action="manual_consultation",
        reason=f"订单已签收 {elapsed_days} 天，超过 {order.return_window_days} 天常规退货期限。",
        next_steps=["如商品存在质量问题，请准备照片后联系人工客服"],
    )

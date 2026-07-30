from datetime import date, timedelta

from app.domain.models import Order, Product


class DemoRepository:
    def __init__(self) -> None:
        product = Product(
            id="P1001",
            name="智能门锁 Pro",
            description="支持指纹、密码和临时访客密码，适用于标准入户门。",
        )
        self._orders = {
            "A1001": Order(
                id="A1001",
                user_id="u-001",
                product=product,
                status="已签收",
                delivered_on=date.today() - timedelta(days=3),
            ),
            "A1002": Order(
                id="A1002",
                user_id="u-001",
                product=product,
                status="已签收",
                delivered_on=date.today() - timedelta(days=10),
            ),
        }

    def get_order_for_user(self, user_id: str, order_id: str) -> Order | None:
        order = self._orders.get(order_id.upper())
        return order if order and order.user_id == user_id else None

    def get_product_by_name(self, message: str) -> Product | None:
        product = next(iter(self._orders.values())).product
        return product if "门锁" in message or "智能锁" in message else None

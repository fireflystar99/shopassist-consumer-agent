from app.data.demo_repository import DemoRepository


def test_order_is_returned_only_to_its_owner() -> None:
    repository = DemoRepository()

    assert repository.get_order_for_user("u-001", "A1001").id == "A1001"
    assert repository.get_order_for_user("u-002", "A1001") is None

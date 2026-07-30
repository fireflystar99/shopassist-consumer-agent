from fastapi.testclient import TestClient

from app.main import app


def test_health_reports_ready() -> None:
    response = TestClient(app).get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ready"}


def test_local_frontend_origin_is_allowed() -> None:
    response = TestClient(app).options(
        "/api/chat/stream",
        headers={"Origin": "http://localhost:5173", "Access-Control-Request-Method": "POST"},
    )

    assert response.headers["access-control-allow-origin"] == "http://localhost:5173"


def test_custom_local_frontend_origin_is_allowed() -> None:
    response = TestClient(app).options(
        "/api/chat/stream",
        headers={"Origin": "http://127.0.0.1:8081", "Access-Control-Request-Method": "POST"},
    )

    assert response.headers["access-control-allow-origin"] == "http://127.0.0.1:8081"

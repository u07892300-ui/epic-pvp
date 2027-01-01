from fastapi.testclient import TestClient

from app import main


def test_orders_history_route_precedes_order_id(monkeypatch):
    # The history handler requires user_id; the dynamic order handler does not.
    monkeypatch.setattr(main, "API_AUTH_KEY", "local-test-key")
    # Instantiate without a context manager so the test does not start the DB or bot.
    client = TestClient(main.app)
    response = client.get("/orders/history", headers={"x-api-key": "local-test-key"})
    assert response.status_code == 422
    assert response.json()["detail"][0]["loc"] == ["query", "user_id"]

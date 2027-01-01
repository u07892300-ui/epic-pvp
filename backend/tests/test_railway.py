import asyncio
import importlib
from pathlib import Path

from fastapi.testclient import TestClient

from app import admin_auth, config, main


def test_owner_and_additional_admins(monkeypatch):
    with monkeypatch.context() as env:
        env.setenv("TG_OWNER_ID", "123456789")
        env.setenv("ADMIN_CHAT_ID", "234567890, 345678901")
        assert importlib.reload(config).ADMIN_CHAT_IDS == {
            "123456789", "234567890", "345678901",
        }
    importlib.reload(config)


def test_railway_serves_mini_app_and_api_on_same_origin(monkeypatch):
    monkeypatch.setattr(main, "MINI_APP_URL", "https://stars.example/")
    monkeypatch.setattr(config, "TG_BOT_USERNAME", "demo_bot")
    monkeypatch.setattr(config, "TG_MINI_APP_SHORT_NAME", "shop")
    # No lifespan: this test does not connect to PostgreSQL or Telegram.
    client = TestClient(main.app)
    assert client.get("/healthz").json() == {"status": "ok"}
    assert "https://t.me/demo_bot/shop" in client.get("/mini-app-config.js").text
    assert client.get("/tonconnect-manifest.json").json()["iconUrl"] == "https://stars.example/icon.png"
    assert client.get("/orders/history").status_code == 401
    assert client.get("/api/raffle/prize/preview", params={"url": "invalid"}).status_code == 400
    if (Path(__file__).resolve().parents[2] / "frontend").is_dir():
        assert "/mini-app-config.js" in client.get("/").text
        assert client.get("/icon.png").status_code == 200


def test_admin_code_is_single_use_and_attempts_are_limited(monkeypatch):
    monkeypatch.setattr(admin_auth, "ADMIN_CHAT_IDS", {"123456789"})
    monkeypatch.setattr(admin_auth, "_otp_code", None)
    monkeypatch.setattr(admin_auth, "_otp_expires_at", None)
    monkeypatch.setattr(admin_auth, "_otp_attempts", 0)
    monkeypatch.setattr(admin_auth, "_sessions", {})
    messages = []

    async def notify_admin(message):
        messages.append(message)

    monkeypatch.setattr(admin_auth, "notify_admin", notify_admin)
    client = TestClient(main.app, base_url="https://stars.example")
    assert client.post("/admin/otp/request").status_code == 200
    code = messages[-1].split("Code: ")[1].splitlines()[0]
    success = client.post("/admin/otp/verify", json={"code": code})
    assert success.status_code == 200
    assert "Secure" in success.headers["set-cookie"]
    assert client.post("/admin/otp/verify", json={"code": code}).status_code == 400

    asyncio.run(admin_auth.send_otp())
    code = messages[-1].split("Code: ")[1].splitlines()[0]
    wrong_code = "111111" if code != "111111" else "222222"
    for _ in range(5):
        assert client.post("/admin/otp/verify", json={"code": wrong_code}).status_code == 400
    assert client.post("/admin/otp/verify", json={"code": code}).status_code == 429

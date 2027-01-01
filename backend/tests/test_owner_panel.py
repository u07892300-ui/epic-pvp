import hashlib
import hmac
import json
from pathlib import Path
from time import time
from urllib.parse import urlencode

from fastapi.testclient import TestClient

from app import admin_auth, main

TOKEN = "123456:test-token-for-owner-tests"


def signed_init_data(user_id, *, age=0):
    data = {"auth_date": str(int(time()) - age), "user": json.dumps({"id": user_id})}
    check = "\n".join(f"{key}={value}" for key, value in sorted(data.items()))
    secret = hmac.new(b"WebAppData", TOKEN.encode(), hashlib.sha256).digest()
    data["hash"] = hmac.new(secret, check.encode(), hashlib.sha256).hexdigest()
    return urlencode(data)


def test_owner_link_requires_verified_telegram_identity(monkeypatch):
    monkeypatch.setattr(main, "BOT_TOKEN", TOKEN)
    monkeypatch.setattr(main, "TG_OWNER_ID", "123456789")
    monkeypatch.setattr(main, "ALLOW_UNVERIFIED_INITDATA", True)
    client = TestClient(main.app)

    def access(value):
        return client.get("/api/owner/access", headers={"X-Telegram-Init-Data": value})

    owner = signed_init_data(123456789)
    response = access(owner)
    assert response.json() == {"owner": True}
    assert response.headers["cache-control"] == "no-store"
    assert access(signed_init_data(987654321)).json() == {"owner": False}
    assert access(owner.replace("123456789", "987654321")).json() == {"owner": False}
    assert access("user=%7B%22id%22%3A123456789%7D").json() == {"owner": False}
    assert client.get("/api/owner/access").json() == {"owner": False}

    monkeypatch.setattr(main, "TG_OWNER_ID", "")
    assert access(owner).json() == {"owner": False}


def test_admin_still_requires_session_when_opened_directly():
    client = TestClient(main.app)
    assert client.get("/admin/settings").status_code == 401
    html = (Path(__file__).resolve().parents[2] / "frontend/index.html").read_text()
    assert 'id="owner-panel-card" hidden' in html
    assert 'src="/js/owner-panel.js"' in html


def test_fresh_telegram_owner_can_sign_in_without_otp(monkeypatch):
    monkeypatch.setattr(main, "BOT_TOKEN", TOKEN)
    monkeypatch.setattr(main, "TG_OWNER_ID", "123456789")
    monkeypatch.setattr(admin_auth, "_sessions", {})
    client = TestClient(main.app, base_url="https://stars.example")

    def sign_in(init_data):
        return client.post("/api/owner/session", headers={"X-Telegram-Init-Data": init_data})

    for invalid in [
        "", signed_init_data(987654321), signed_init_data(123456789, age=601),
        signed_init_data(123456789, age=-3600),
    ]:
        response = sign_in(invalid)
        assert response.status_code == 403
        assert "set-cookie" not in response.headers

    result = sign_in(signed_init_data(123456789))
    assert result.status_code == 200
    assert "HttpOnly" in result.headers["set-cookie"]
    assert "Secure" in result.headers["set-cookie"]
    assert "SameSite=strict" in result.headers["set-cookie"]
    panel = client.get("/admin/panel")
    assert "Admin Login" not in panel.text
    assert 'data-page="store" hidden' not in panel.text
    assert client.post("/admin/logout").status_code == 200
    assert client.get("/admin/store").status_code == 401


def test_otp_admin_cannot_use_new_owner_only_controls(monkeypatch):
    monkeypatch.setattr(admin_auth, "_sessions", {})
    client = TestClient(main.app, base_url="https://stars.example")
    client.cookies.set(admin_auth.COOKIE_NAME, admin_auth.set_session())
    assert client.get("/admin/store").status_code == 403
    assert client.post("/admin/store", json={"checkout_enabled": False}).status_code == 403
    assert client.get("/admin/orders").status_code == 403
    assert 'data-page="store" hidden' in client.get("/admin/panel").text

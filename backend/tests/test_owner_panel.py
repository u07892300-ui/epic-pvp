import hashlib
import hmac
import json
from pathlib import Path
from urllib.parse import urlencode

from fastapi.testclient import TestClient

from app import main

TOKEN = "123456:test-token-for-owner-tests"


def signed_init_data(user_id):
    data = {"auth_date": "1700000000", "user": json.dumps({"id": user_id})}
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


def test_owner_entry_does_not_bypass_admin_otp():
    client = TestClient(main.app)
    assert client.get("/admin/settings").status_code == 401
    html = (Path(__file__).resolve().parents[2] / "frontend/index.html").read_text()
    assert 'id="owner-panel-card" hidden' in html
    assert 'src="/js/owner-panel.js"' in html

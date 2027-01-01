import asyncio
from types import SimpleNamespace

import pytest
from fastapi import HTTPException

from app import config
from app.store_controls import payment_capabilities, require_checkout
from bot import ensure_bot_username
import bot


PROVIDER_KEYS = (
    "TON_WALLET_MNEMONICS", "TON_WALLET_ADDRESS",
    "FRAGMENT_WALLET_MNEMONICS", "FRAGMENT_COOKIES", "FRAGMENT_COOKIES_JSON",
    "FRAGMENT_COOKIE_STEL_DT", "FRAGMENT_COOKIE_STEL_SSID", "FRAGMENT_COOKIE_STEL_TOKEN",
    "FRAGMENT_COOKIE_STEL_TON_TOKEN", "PYROFORK_API_ID", "PYROFORK_API_HASH",
    "PYROFORK_SESSION", "PYROFORK_SESSION_DIR", "PYROFORK_SESSION_STRING",
    "CRYPTOBOT_TOKEN", "PLATEGA_MERCHANT_ID", "PLATEGA_SECRET", "TONCONNECT_WALLET_ADDRESS",
)


def test_bot_identity_from_token_and_explicit_override(monkeypatch):
    calls = []

    class FakeBot:
        async def get_me(self):
            calls.append(1)
            return SimpleNamespace(username="real_example_bot")

    monkeypatch.setattr(config, "TG_BOT_USERNAME", "")
    monkeypatch.setattr(config, "TG_MINI_APP_SHORT_NAME", "app")
    monkeypatch.setattr(bot, "get_bot", lambda: FakeBot())
    assert asyncio.run(ensure_bot_username()) == "real_example_bot"
    assert config.bot_link() == "https://t.me/real_example_bot"
    assert config.mini_app_link() == "https://t.me/real_example_bot/app"
    assert asyncio.run(ensure_bot_username()) == "real_example_bot"
    assert len(calls) == 1

    monkeypatch.setattr(config, "TG_BOT_USERNAME", "manual_bot")
    assert asyncio.run(ensure_bot_username()) == "manual_bot"
    assert len(calls) == 1


def test_domain_uses_railway_and_explicit_override(monkeypatch):
    monkeypatch.delenv("MINI_APP_URL", raising=False)
    monkeypatch.setenv("RAILWAY_PUBLIC_DOMAIN", "test.up.railway.app")
    assert config.mini_app_url() == "https://test.up.railway.app"
    monkeypatch.setenv("MINI_APP_URL", "https://custom.example/app")
    assert config.mini_app_url() == "https://custom.example/app"
    monkeypatch.delenv("RAILWAY_PUBLIC_DOMAIN")
    monkeypatch.delenv("MINI_APP_URL")
    assert config.mini_app_url() == ""


def test_minimal_environment_hides_unconfigured_payments(monkeypatch):
    for key in PROVIDER_KEYS:
        monkeypatch.delenv(key, raising=False)
    monkeypatch.setenv("BOT_TOKEN", "synthetic")
    caps = payment_capabilities()
    assert caps == {
        "stars_delivery": False, "gift_delivery": False,
        "crypto_enabled": False, "platega_enabled": False, "ton_enabled": False,
        "stars_invoice_enabled": True,
    }


def test_configured_sender_capabilities_are_product_specific(monkeypatch, tmp_path):
    for key in PROVIDER_KEYS:
        monkeypatch.delenv(key, raising=False)
    monkeypatch.setenv("BOT_TOKEN", "synthetic")
    monkeypatch.setenv("FRAGMENT_WALLET_MNEMONICS", " ".join(f"word{i}" for i in range(1, 25)))
    monkeypatch.setenv("FRAGMENT_COOKIES", "{}")
    assert not payment_capabilities()["stars_delivery"]

    monkeypatch.setenv("FRAGMENT_WALLET_MNEMONICS", " ".join(["fixture"] * 24))
    monkeypatch.setenv("CRYPTOBOT_TOKEN", "fixture")
    monkeypatch.setenv("PYROFORK_API_ID", "42")
    monkeypatch.setenv("PYROFORK_API_HASH", "fixture")
    monkeypatch.setenv("PYROFORK_SESSION_DIR", str(tmp_path))
    monkeypatch.setenv("PYROFORK_SESSION", "sender.session")
    assert payment_capabilities()["stars_delivery"] is True
    assert payment_capabilities()["gift_delivery"] is False
    (tmp_path / "sender.session").touch()
    assert payment_capabilities()["gift_delivery"] is True

    class EmptyQuery:
        def filter(self, *_):
            return self
        def first(self):
            return None

    class EmptyDB:
        def query(self, *_):
            return EmptyQuery()

    require_checkout(EmptyDB(), "stars", "crypto_enabled")
    with pytest.raises(HTTPException) as exc:
        require_checkout(EmptyDB(), "stars", "platega_enabled")
    assert exc.value.status_code == 503


def test_failed_bot_identity_does_not_use_original_bot_link(monkeypatch):
    from fastapi.testclient import TestClient
    from app import main

    async def unavailable():
        raise RuntimeError("temporary failure")

    monkeypatch.setattr(config, "TG_BOT_USERNAME", "")
    monkeypatch.setattr(main, "ensure_bot_username", unavailable)
    response = TestClient(main.app).get("/mini-app-config.js")
    assert response.status_code == 200
    assert '"miniAppLink": ""' in response.text
    assert "more_stars_bot" not in response.text


def test_bot_start_uses_osamu_brand(monkeypatch):
    messages = []

    async def ready():
        return "fixture_bot"

    async def answer(text, **kwargs):
        messages.append((text, kwargs))

    class Message:
        text = "/start"

    message = Message()
    message.answer = answer
    monkeypatch.setattr(bot, "get_bot", lambda: object())
    monkeypatch.setattr(bot, "ensure_bot_username", ready)
    monkeypatch.setattr(bot.config, "mini_app_link", lambda: "https://t.me/fixture_bot/app")
    monkeypatch.setattr(bot, "TG_CHANNEL_URL", "https://t.me/fixture_channel")
    dispatcher = bot.build_admin_dispatcher(set())
    handler = next(item.callback for item in dispatcher.message.handlers if item.callback.__name__ == "cmd_start")
    asyncio.run(handler(message))
    assert "Osamu Topup" in messages[0][0]
    assert messages[0][1]["reply_markup"].inline_keyboard[1][0].text == "Канал Osamu Topup"


def test_payment_confirmation_survives_failed_identity_lookup(monkeypatch):
    messages = []

    class FakeBot:
        async def get_me(self):
            raise RuntimeError("temporary failure")

        async def send_message(self, **kwargs):
            messages.append(kwargs)

    monkeypatch.setattr(config, "TG_BOT_USERNAME", "")
    monkeypatch.setattr(bot, "get_bot", FakeBot)
    asyncio.run(bot.send_user_message(123, "Gift"))
    assert len(messages) == 1
    assert "Gift" in messages[0]["text"]
    assert "more_stars_bot" not in messages[0]["text"]

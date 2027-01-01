"""Database contract tests. Run only with a disposable local MongoDB replica set."""
import asyncio
import os
import uuid

import pytest

pytestmark = pytest.mark.skipif(
    os.environ.get("EPIC_DISPOSABLE_DATABASE") != "1",
    reason="Requires an explicitly configured disposable MongoDB test database",
)

from app import main
from app.database import SessionLocal
from app.db_init import init_schema
from app.models import Order, PromoCode, PromoRedemption, PromoReservation
from app.promo_service import reserve_promo


@pytest.fixture
def db():
    init_schema()
    session = SessionLocal()
    yield session
    session.close()


def test_promo_reservation_redeems_only_once(db):
    suffix = uuid.uuid4().hex
    code = "TEST" + suffix.upper()
    user = "user-" + suffix
    order_id = "order-" + suffix
    try:
        db.add(PromoCode(code=code, percent=10, max_uses=1, uses=0, active=True))
        db.commit()
        reservation = reserve_promo(code, user, db)
        assert reservation is not None
        assert reserve_promo(code, user, db).id == reservation.id
        assert reserve_promo(code, "other-" + suffix, db) is None
        order = Order(order_id=order_id, user_id=user, promo_code=code, promo_redeemed=False)
        db.add(order)
        db.commit()
        main._redeem_promo_if_needed(order, db)
        main._redeem_promo_if_needed(order, db)
        assert db.query(PromoCode).filter_by(code=code).one().uses == 1
        assert db.query(PromoRedemption).filter_by(order_id=order_id).count() == 1
        assert db.query(PromoReservation).filter_by(code=code).count() == 0
    finally:
        db.rollback()
        db.query(PromoRedemption).filter_by(order_id=order_id).delete()
        db.query(PromoReservation).filter_by(code=code).delete()
        db.query(Order).filter_by(order_id=order_id).delete()
        db.query(PromoCode).filter_by(code=code).delete()
        db.commit()


def test_concurrent_gift_delivery_claim_only_sends_once(db, monkeypatch):
    order_id = "order-" + uuid.uuid4().hex
    db.add(Order(order_id=order_id, user_id="test", recipient="1234", product_type="gift",
                 status="paid", gift_id=1234, gift_status="retry"))
    db.commit()
    calls = []

    async def run():
        started = asyncio.Event()
        finish = asyncio.Event()

        async def send(**kwargs):
            calls.append(kwargs)
            started.set()
            await finish.wait()

        async def no_notify(*args, **kwargs):
            pass

        monkeypatch.setattr(main, "send_star_gift", send)
        monkeypatch.setattr(main, "_safe_send_user_message", no_notify)
        monkeypatch.setattr(main, "_send_gift_audit_if_needed", no_notify)
        first, second = SessionLocal(), SessionLocal()
        try:
            a = first.query(Order).filter_by(order_id=order_id).one()
            b = second.query(Order).filter_by(order_id=order_id).one()
            pending = asyncio.create_task(main._fulfill_order_if_needed(a, first))
            await asyncio.wait_for(started.wait(), timeout=3)
            try:
                await asyncio.wait_for(main._fulfill_order_if_needed(b, second), timeout=3)
            finally:
                finish.set()
                await asyncio.wait_for(pending, timeout=3)
            await main._fulfill_order_if_needed(a, first)
        finally:
            first.close()
            second.close()

    try:
        asyncio.run(run())
        db.expire_all()
        assert len(calls) == 1
        saved = db.query(Order).filter_by(order_id=order_id).one()
        assert saved.gift_status == "success"
        assert saved.gift_in_progress is False
    finally:
        db.rollback()
        db.query(Order).filter_by(order_id=order_id).delete()
        db.commit()


def test_stale_write_rolls_back_cross_collection_changes(db):
    from app.database import ConcurrentWrite
    from app.models import PaymentTransaction

    order_id = "conflict-" + uuid.uuid4().hex
    db.add(Order(order_id=order_id, status="pending"))
    db.commit()
    try:
        with SessionLocal() as stale, SessionLocal() as winner:
            previous = stale.query(Order).filter_by(order_id=order_id).one()
            current = winner.query(Order).filter_by(order_id=order_id).one()
            current.status = "paid"
            winner.commit()
            previous.status = "failed"
            stale.add(PaymentTransaction(order_id=order_id, provider="test"))
            with pytest.raises(ConcurrentWrite):
                stale.commit()
        assert db.query(Order).filter_by(order_id=order_id).one().status == "paid"
        assert db.query(PaymentTransaction).filter_by(order_id=order_id).count() == 0
    finally:
        db.query(Order).filter_by(order_id=order_id).delete()
        db.commit()


def test_mongo_reports_and_sorting(db):
    from app.models import AppEvent, GiftCatalog
    from app.raffle_utils import raffle_totals
    from app.utils import now_msk
    from datetime import timedelta

    user_id = uuid.uuid4().hex
    base = uuid.uuid4().int % (10**15)
    now = now_msk()
    start, end = now - timedelta(minutes=1), now + timedelta(minutes=1)
    db.add(Order(order_id=user_id, user_id=user_id, status="paid", product_type="stars", quantity=55))
    db.add(AppEvent(event_type=user_id, user_id=user_id))
    db.add(AppEvent(event_type=user_id, user_id=user_id))
    db.add(AppEvent(event_type=user_id))
    db.add(GiftCatalog(gift_id=base, title="last", price_rub=1))
    db.add(GiftCatalog(gift_id=base + 1, title="first", price_rub=1, sort_order=1))
    db.commit()
    try:
        assert db.event_counts(user_id, start, end) == (3, 1)
        assert next(row.total for row in raffle_totals(db, start, end) if row.user_id == user_id) == 55
        rows = db.query(GiftCatalog).filter(GiftCatalog.gift_id.in_([base, base + 1])).order_by(
            GiftCatalog.sort_order.asc().nulls_last()
        ).all()
        assert [row.title for row in rows] == ["first", "last"]
    finally:
        db.query(Order).filter_by(order_id=user_id).delete()
        db.query(AppEvent).filter_by(event_type=user_id).delete()
        db.query(GiftCatalog).filter(GiftCatalog.gift_id.in_([base, base + 1])).delete()
        db.commit()


def test_public_and_admin_routes_use_mongo(db, monkeypatch):
    from fastapi.testclient import TestClient
    from app import admin_auth
    from app.models import AdminSetting

    monkeypatch.setattr(admin_auth, "_sessions", {})
    token = admin_auth.set_session()
    # No lifespan: the fixture initializes the DB without starting Telegram.
    client = TestClient(main.app, base_url="https://example.test")
    client.cookies.set("admin_otp", token)
    try:
        assert client.post("/admin/settings", json={"stars_rate_1": 2.75}).status_code == 200
        assert client.get("/api/settings/public").json()["stars_rate_1"] == 2.75
        assert client.post("/api/analytics/visit").status_code == 200
        assert client.get("/admin/analytics").status_code == 200
        assert client.get("/api/raffle/summary", params={"user_id": "synthetic-user"}).status_code == 200
    finally:
        db.query(AdminSetting).filter_by(key="STARS_RATE_1").delete()
        db.commit()


def test_owner_controls_checkout_catalog_and_order_lookup(db, monkeypatch):
    from fastapi.testclient import TestClient
    from app import admin_auth
    from app.models import AdminSetting, GiftCatalog
    from app.store_controls import STORE_CONTROLS_KEY

    monkeypatch.setattr(main, "API_AUTH_KEY", "fixture-orders-key")
    monkeypatch.setattr(main, "TONCONNECT_WALLET_ADDRESS", "fixture-unused")
    monkeypatch.setattr(admin_auth, "_sessions", {})
    owner = TestClient(main.app, base_url="https://stars.example")
    owner.cookies.set(admin_auth.COOKIE_NAME, admin_auth.set_session(owner=True))
    customer = TestClient(main.app, base_url="https://stars.example")
    order_id = "lookup-" + uuid.uuid4().hex
    gift_id = 5852012345678901234
    db.add(Order(order_id=order_id, user_id="7654321", product_type="gift",
                 status="paid", gift_status="success", amount_rub=10))
    db.commit()
    try:
        assert owner.get("/admin/store").json()["checkout_enabled"] is True
        assert owner.post("/admin/store", json={"support_url": "http://test.example"}).status_code == 422
        assert owner.post("/admin/store", json={"crypto_enabled": "false"}).status_code == 422
        update = {"checkout_enabled": False, "support_url": "https://t.me/fixture"}
        assert owner.post("/admin/store", json=update).status_code == 200
        controls = customer.get("/api/settings/public").json()["store_controls"]
        assert controls["checkout_enabled"] is False
        assert controls["support_url"] == "https://t.me/fixture"
        headers = {"x-api-key": "fixture-orders-key"}
        payload = {"user_id": "7654321", "product_type": "stars", "recipient": "@fixture",
                   "quantity": 100, "amount_rub": 120, "currency": "USDT"}
        assert customer.post("/orders/crypto", headers=headers, json=payload).status_code == 503
        assert customer.get(f"/orders/{order_id}", headers=headers).json()["status"] == "paid"
        assert owner.post("/admin/store", json={"checkout_enabled": True, "crypto_enabled": False}).status_code == 200
        assert customer.post("/orders/crypto", headers=headers, json=payload).status_code == 503
        result = owner.get("/admin/orders", params={"order_id": order_id, "status": "paid"}).json()["orders"]
        assert len(result) == 1
        assert result[0]["delivery_status"] == "success"

        gift = {"gift_id": str(gift_id), "title": "Fixture", "price_rub": 5, "price_stars": 12, "active": True}
        assert owner.post("/admin/gifts", json=gift).status_code == 200
        assert any(row["gift_id"] == str(gift_id) for row in customer.get("/api/gifts").json()["gifts"])
        gift["active"] = False
        assert owner.post("/admin/gifts", json=gift).status_code == 200
        assert not any(row["gift_id"] == str(gift_id) for row in customer.get("/api/gifts").json()["gifts"])
    finally:
        db.query(AdminSetting).filter_by(key=STORE_CONTROLS_KEY).delete()
        db.query(Order).filter_by(order_id=order_id).delete()
        db.query(GiftCatalog).filter_by(gift_id=gift_id).delete()
        db.commit()


def test_three_variable_startup_with_synthetic_telegram(db, monkeypatch):
    from fastapi.testclient import TestClient
    from app import admin_auth, config
    from test_owner_panel import TOKEN, signed_init_data
    import bot

    class SyntheticBot:
        async def get_me(self):
            return type("Identity", (), {"username": "my_fixture_bot"})()

    class SyntheticDispatcher:
        async def start_polling(self, _):
            await asyncio.Event().wait()

    async def idle():
        await asyncio.Event().wait()

    for key in (
        "FRAGMENT_WALLET_MNEMONICS", "FRAGMENT_COOKIES", "FRAGMENT_COOKIES_JSON",
        "FRAGMENT_COOKIE_STEL_DT", "FRAGMENT_COOKIE_STEL_SSID", "FRAGMENT_COOKIE_STEL_TOKEN",
        "FRAGMENT_COOKIE_STEL_TON_TOKEN", "PYROFORK_API_ID", "PYROFORK_API_HASH",
        "PYROFORK_SESSION_STRING", "CRYPTOBOT_TOKEN", "PLATEGA_MERCHANT_ID",
        "PLATEGA_SECRET", "TONCONNECT_WALLET_ADDRESS",
    ):
        monkeypatch.delenv(key, raising=False)
    monkeypatch.setenv("BOT_TOKEN", TOKEN)
    monkeypatch.setattr(config, "TG_BOT_USERNAME", "")
    monkeypatch.setattr(config, "TG_MINI_APP_SHORT_NAME", "app")
    monkeypatch.setattr(main, "BOT_TOKEN", TOKEN)
    monkeypatch.setattr(main, "TG_OWNER_ID", "123456789")
    monkeypatch.setattr(main, "MINI_APP_URL", "https://fixture.up.railway.app")
    monkeypatch.setattr(main, "API_AUTH_KEY", "fixture-orders-key")
    monkeypatch.setattr(admin_auth, "_sessions", {})
    monkeypatch.setattr(bot, "get_bot", SyntheticBot)
    monkeypatch.setattr(main, "get_bot", SyntheticBot)
    monkeypatch.setattr(main, "build_admin_dispatcher", lambda _: SyntheticDispatcher())
    for name in ("_daily_report_loop", "_availability_loop", "_payment_sync_loop", "_gift_retry_loop"):
        monkeypatch.setattr(main, name, idle)

    with TestClient(main.app, base_url="https://fixture.up.railway.app") as client:
        for path in ("/healthz", "/api/healthz"):
            health = client.get(path)
            assert health.status_code == 200
            assert health.json() == {"status": "ok"}
        assert "https://t.me/my_fixture_bot/app" in client.get("/mini-app-config.js").text
        assert client.get("/tonconnect-manifest.json").json()["url"] == "https://fixture.up.railway.app"
        caps = client.get("/api/settings/public").json()["payment_capabilities"]
        assert not caps["stars_delivery"] and not caps["gift_delivery"]
        assert not caps["crypto_enabled"] and not caps["platega_enabled"] and not caps["ton_enabled"]
        headers = {"x-api-key": "fixture-orders-key"}
        order = {"user_id": "123456789", "recipient": "self", "product_type": "stars",
                 "quantity": 100, "amount_rub": 120, "currency": "USDT"}
        for method in ("crypto", "platega", "tonconnect"):
            assert client.post(f"/orders/{method}", headers=headers, json=order).status_code == 503
        gift = {"user_id": "123456789", "recipient": "self", "product_type": "gift",
                "gift_id": 1234, "amount_rub": 120}
        assert client.post("/orders/stars", headers=headers, json=gift).status_code == 503
        owner = client.post("/api/owner/session", headers={"X-Telegram-Init-Data": signed_init_data(123456789)})
        assert owner.status_code == 200
        assert "Store controls" in client.get("/admin/panel").text

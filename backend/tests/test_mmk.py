import asyncio
import os
from concurrent.futures import ThreadPoolExecutor
from datetime import timedelta
from threading import Barrier
from uuid import uuid4

import pytest
from fastapi.testclient import TestClient

from app import admin_auth, config, main, mmk_payout
from app.api import mmk
from app.database import mongo_db
from app.db_init import init_schema
from app.mmk_ledger import InsufficientBalance, LedgerConflict, MmkLedger, RateChanged, purchase_nano
from test_owner_panel import TOKEN, signed_init_data

pytestmark = pytest.mark.skipif(os.environ.get("EPIC_DISPOSABLE_DATABASE") != "1",
                              reason="Requires a disposable MongoDB replica set")

BUYER = "842200123"
OTHER = "842200124"
OWNER = "842200125"
SENDER = "0:" + "a" * 64
RECIPIENT = "0:" + "b" * 64


@pytest.fixture
def ledger():
    init_schema()
    db = mongo_db()
    db.mmk_config.delete_one({"_id": "ton_rate"})
    try:
        yield MmkLedger(db)
    finally:
        db.mmk_entries.delete_many({"user_id": {"$in": [BUYER, OTHER]}})
        db.mmk_accounts.delete_many({"_id": {"$in": [BUYER, OTHER]}})
        db.mmk_config.delete_one({"_id": "ton_rate"})


def test_mmk_exact_rate_and_concurrent_duplicate_debits(ledger):
    assert purchase_nano(4300) == 10**9
    assert purchase_nano(2150) == 500_000_000
    assert purchase_nano(1) == 232558
    key = str(uuid4())
    ledger.adjust(BUYER, 8600, "Existing payment", OWNER, key)
    assert ledger.adjust(BUYER, 8600, "Existing payment", OWNER, key)["balance_after_mmk"] == 8600
    with pytest.raises(LedgerConflict):
        ledger.adjust(BUYER, 9000, "Different amount", OWNER, key)
    with ThreadPoolExecutor(max_workers=2) as pool:
        keys = [str(uuid4()), str(uuid4())]
        attempted = [pool.submit(ledger.purchase, BUYER, 4300, RECIPIENT, SENDER, k) for k in keys]
        successful = [future.result() for future in attempted if future.exception() is None]
    assert len(successful) == 1
    assert ledger.overview(BUYER)[0]["balance"] == 4300
    with pytest.raises(InsufficientBalance):
        ledger.adjust(BUYER, -4301, "Deduction", OWNER, str(uuid4()))
    ledger.cancel_queued(successful[0]["_id"], OWNER)
    ledger.cancel_queued(successful[0]["_id"], OWNER)
    account, entries = ledger.overview(BUYER)
    assert account["balance"] == 8600 and not account.get("pending_purchase")
    assert [row["kind"] for row in entries].count("refund") == 1


def test_mmk_requires_signed_buyer_and_verified_owner(ledger, monkeypatch):
    monkeypatch.setattr(config, "BOT_TOKEN", TOKEN)
    monkeypatch.setattr(config, "TG_OWNER_ID", OWNER)
    monkeypatch.setattr(mmk, "funding_address", lambda: SENDER)
    client = TestClient(main.app, base_url="https://stars.example")
    owner = TestClient(main.app, base_url="https://stars.example")
    owner.cookies.set(admin_auth.COOKIE_NAME, admin_auth.set_session(owner=True))
    admin = TestClient(main.app, base_url="https://stars.example")
    admin.cookies.set(admin_auth.COOKIE_NAME, admin_auth.set_session())
    headers = {"X-Telegram-Init-Data": signed_init_data(int(BUYER))}
    assert client.get("/api/mmk").status_code == 401
    assert client.get("/api/mmk", headers={"X-Telegram-Init-Data": signed_init_data(int(BUYER), age=601)}).status_code == 401
    assert admin.get(f"/admin/mmk/{BUYER}").status_code == 403
    adjustment = {"operation": "credit", "amount_mmk": 4300, "reason": "Recorded payment", "request_id": str(uuid4())}
    assert admin.post(f"/admin/mmk/{BUYER}/adjust", json=adjustment).status_code == 403
    assert owner.post(f"/admin/mmk/{BUYER}/adjust", json=adjustment).json()["balance_mmk"] == 4300
    assert client.get("/api/mmk", headers=headers).json()["balance_mmk"] == 4300
    assert client.get("/api/mmk", headers={"X-Telegram-Init-Data": signed_init_data(int(OTHER))}).json()["balance_mmk"] == 0
    purchase = {"amount_mmk": 4300, "wallet_address": RECIPIENT, "request_id": str(uuid4()),
                "expected_rate_mmk_per_ton": 4300}
    assert client.post("/api/mmk/purchases", headers=headers,
                       json={**purchase, "amount_mmk": 429}).status_code == 422
    assert client.post("/api/mmk/purchases", headers=headers, json={**purchase, "user_id": OTHER}).status_code == 422
    assert client.post("/api/mmk/purchases", headers=headers, json={**purchase, "wallet_address": SENDER}).status_code == 422
    response = client.post("/api/mmk/purchases", headers=headers, json=purchase)
    assert response.status_code == 200 and response.json()["amount_nano"] == "1000000000"
    assert client.post("/api/mmk/purchases", headers=headers, json=purchase).json()["id"] == response.json()["id"]
    assert client.get("/api/mmk", headers=headers).json()["balance_mmk"] == 0
    assert owner.get(f"/admin/mmk/{BUYER}").json()["entries"][0]["status"] == "queued"
    cancel_path = f"/admin/mmk/purchases/{response.json()['id']}/cancel"
    assert admin.post(cancel_path).status_code == 403
    assert owner.post(cancel_path).json()["balance_mmk"] == 4300
    debit = {**adjustment, "operation": "debit", "amount_mmk": 2150, "request_id": str(uuid4())}
    assert owner.post(f"/admin/mmk/{BUYER}/adjust", json=debit).json()["balance_mmk"] == 2150
    minimum = client.post("/api/mmk/purchases", headers=headers,
                          json={**purchase, "amount_mmk": 430, "request_id": str(uuid4())})
    assert minimum.status_code == 200 and minimum.json()["amount_nano"] == "100000000"


def test_owner_rate_changes_protect_quotes_and_existing_purchases(ledger, monkeypatch):
    monkeypatch.setattr(config, "BOT_TOKEN", TOKEN)
    monkeypatch.setattr(config, "TG_OWNER_ID", OWNER)
    monkeypatch.setattr(mmk, "funding_address", lambda: SENDER)
    client = TestClient(main.app)
    owner = TestClient(main.app)
    owner.cookies.set(admin_auth.COOKIE_NAME, admin_auth.set_session(owner=True))
    admin = TestClient(main.app)
    admin.cookies.set(admin_auth.COOKIE_NAME, admin_auth.set_session())
    headers = {"X-Telegram-Init-Data": signed_init_data(int(BUYER))}
    ledger.adjust(BUYER, 10000, "Recorded payment", OWNER, str(uuid4()))
    assert owner.get("/admin/mmk-rate").json()["rate_mmk_per_ton"] == 4300
    assert admin.post("/admin/mmk-rate", json={"rate_mmk_per_ton": 5000}).status_code == 403
    assert owner.post("/admin/mmk-rate", json={"rate_mmk_per_ton": 0}).status_code == 422
    assert owner.post("/admin/mmk-rate", json={"rate_mmk_per_ton": 5000}).status_code == 200
    view = client.get("/api/mmk", headers=headers).json()
    assert (view["rate_mmk_per_ton"], view["min_purchase_mmk"]) == (5000, 500)
    purchase = {"amount_mmk": 5000, "wallet_address": RECIPIENT, "request_id": str(uuid4())}
    stale = client.post("/api/mmk/purchases", headers=headers,
                        json={**purchase, "expected_rate_mmk_per_ton": 4300})
    assert stale.status_code == 409 and stale.json()["detail"] == "ton_rate_changed"
    assert client.post("/api/mmk/purchases", headers=headers, json=purchase).status_code == 409
    assert ledger.overview(BUYER)[0]["balance"] == 10000
    payload = {**purchase, "expected_rate_mmk_per_ton": 5000}
    accepted = client.post("/api/mmk/purchases", headers=headers, json=payload)
    assert accepted.status_code == 200
    assert accepted.json()["amount_nano"] == "1000000000"
    assert accepted.json()["rate_mmk_per_ton"] == 5000
    assert owner.post("/admin/mmk-rate", json={"rate_mmk_per_ton": 6001}).status_code == 200
    replay = client.post("/api/mmk/purchases", headers=headers, json=payload)
    assert replay.status_code == 200 and replay.json()["amount_nano"] == "1000000000"
    # Existing requests from older clients can be retried without another debit.
    ledger.db.mmk_entries.update_one({"_id": accepted.json()["id"]}, {"$unset": {"rate_mmk_per_ton": ""}})
    legacy_replay = client.post("/api/mmk/purchases", headers=headers, json=purchase)
    assert legacy_replay.status_code == 200 and legacy_replay.json()["id"] == accepted.json()["id"]
    assert ledger.overview(BUYER)[0]["balance"] == 5000
    assert client.get("/api/mmk", headers=headers).json()["min_purchase_mmk"] == 601


def test_rate_update_racing_purchase_never_charges_at_a_different_rate(ledger):
    ledger.adjust(BUYER, 10000, "Recorded payment", OWNER, str(uuid4()))
    ledger.set_rate(5000, OWNER)
    barrier = Barrier(2)

    def buy():
        barrier.wait()
        try:
            return ledger.purchase(BUYER, 5000, RECIPIENT, SENDER, str(uuid4()), expected_rate=5000)
        except RateChanged:
            return None

    def update():
        barrier.wait()
        ledger.set_rate(6000, OWNER)

    with ThreadPoolExecutor(max_workers=2) as workers:
        purchase = workers.submit(buy)
        change = workers.submit(update)
        row = purchase.result()
        change.result()
    assert ledger.get_rate() == 6000
    balance, _ = ledger.overview(BUYER)
    if row:
        assert row["rate_mmk_per_ton"] == 5000 and row["amount_nano"] == "1000000000"
        assert balance["balance"] == 5000
    else:
        assert balance["balance"] == 10000


def test_only_verified_owner_sees_why_ton_checkout_is_disabled(ledger, monkeypatch):
    monkeypatch.setattr(config, "BOT_TOKEN", TOKEN)
    monkeypatch.setattr(config, "TG_OWNER_ID", OWNER)
    monkeypatch.setenv("TON_WALLET_ADDRESS", SENDER)
    monkeypatch.delenv("TON_WALLET_MNEMONICS", raising=False)
    monkeypatch.setattr(mmk, "_enabled", lambda session: True)
    client = TestClient(main.app)
    owner = {"X-Telegram-Init-Data": signed_init_data(int(OWNER))}
    buyer = {"X-Telegram-Init-Data": signed_init_data(int(BUYER))}

    owner_view = client.get("/api/mmk", headers=owner).json()
    assert owner_view["purchase_available"] is False
    assert owner_view["purchase_unavailable_reason"] == "wallet_mnemonic_missing"
    buyer_view = client.get("/api/mmk", headers=buyer).json()
    assert buyer_view["purchase_available"] is False
    assert "purchase_unavailable_reason" not in buyer_view

    monkeypatch.setattr(mmk, "_enabled", lambda session: False)
    assert client.get("/api/mmk", headers=owner).json()["purchase_unavailable_reason"] == "store_disabled"


def test_queue_timeout_refunds_once_even_with_a_submitted_purchase(ledger):
    for user in (BUYER, OTHER):
        ledger.adjust(user, 430, "Recorded payment", OWNER, str(uuid4()))
    queued = ledger.purchase(BUYER, 430, RECIPIENT, SENDER, str(uuid4()))
    submitted = ledger.purchase(OTHER, 430, RECIPIENT, SENDER, str(uuid4()))
    ledger.expire_queued()
    assert ledger.overview(BUYER)[0]["balance"] == 0
    ledger.db.mmk_entries.update_one({"_id": queued["_id"]}, {"$set": {
        "created_at": queued["created_at"] - timedelta(minutes=1), "waiting_funds": True,
    }})
    assert ledger.start_transfer(queued["_id"]) is None
    assert ledger.start_transfer(submitted["_id"])
    ledger.db.mmk_entries.update_one({"_id": submitted["_id"]}, {"$set": {
        "created_at": submitted["created_at"] - timedelta(minutes=1),
    }})
    with ThreadPoolExecutor(max_workers=2) as workers:
        list(workers.map(lambda _: ledger.expire_queued(), range(2)))
    balance, entries = ledger.overview(BUYER)
    assert balance["balance"] == 430 and not balance.get("pending_purchase")
    refunds = [row for row in entries if row["kind"] == "refund"]
    assert len(refunds) == 1 and refunds[0]["delta_mmk"] == 430
    assert next(row for row in entries if row["_id"] == queued["_id"])["refund_reason"] == "queue_timeout"
    assert ledger.overview(OTHER)[0]["pending_purchase"] == submitted["_id"]


def test_payouts_are_reconciled_without_rebroadcasting_after_timeout(ledger, monkeypatch):
    ledger.adjust(BUYER, 4300, "Recorded payment", OWNER, str(uuid4()))
    purchase = ledger.purchase(BUYER, 4300, RECIPIENT, SENDER, str(uuid4()))
    monkeypatch.setattr(mmk_payout, "funding_address", lambda: SENDER)
    sent = []
    pool_has_funds = False
    confirmed = False

    async def balance(*args):
        return 2 * 10**9 if pool_has_funds else 0

    async def send(sender, destination, amount, comment):
        assert mmk_payout.mainnet_address(destination) == RECIPIENT
        assert amount == 10**9 and sender == SENDER
        assert comment == mmk_payout.payout_reference(purchase["transfer_ref"])
        assert BUYER not in comment
        assert ledger.db.mmk_entries.find_one({"_id": purchase["_id"]})["status"] == "submitted"
        sent.append(comment)
        raise TimeoutError("synthetic uncertain response")

    async def match(*args, **kwargs):
        assert kwargs["sender"] == SENDER and kwargs["recipient"] == RECIPIENT
        assert kwargs["amount_nano"] == "1000000000"
        return "synthetic-transfer" if confirmed else None

    monkeypatch.setattr(mmk_payout, "active_wallet_balance", balance)
    monkeypatch.setattr(mmk_payout, "send_from_owner_wallet", send)
    monkeypatch.setattr(mmk_payout, "find_finalized_transfer", match)

    async def run():
        nonlocal pool_has_funds, confirmed
        await mmk_payout.process_mmk_payout(ledger.db, "https://indexer.example", None)
        assert ledger.db.mmk_entries.find_one({"_id": purchase["_id"]})["waiting_funds"] and not sent
        pool_has_funds = True
        await mmk_payout.process_mmk_payout(ledger.db, "https://indexer.example", None)
        with pytest.raises(LedgerConflict):
            ledger.cancel_queued(purchase["_id"], OWNER)
        await mmk_payout.process_mmk_payout(ledger.db, "https://indexer.example", None)
        confirmed = True
        await mmk_payout.process_mmk_payout(ledger.db, "https://indexer.example", None)
        await mmk_payout.process_mmk_payout(ledger.db, "https://indexer.example", None)
        assert len(sent) == 1
        account, rows = ledger.overview(BUYER)
        assert account["balance"] == 0 and not account.get("pending_purchase")
        assert rows[0]["status"] == "sent" and rows[0]["tx_hash"] == "synthetic-transfer"

    asyncio.run(run())

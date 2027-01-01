from typing import Annotated, Literal

from fastapi import APIRouter, HTTPException, Path, Request
from fastapi.responses import JSONResponse
from fastapi.encoders import jsonable_encoder
from pydantic import UUID4, BaseModel, ConfigDict, Field, StringConstraints

from .. import admin_auth, config
from ..database import SessionLocal
from ..mmk_ledger import MAX_MMK, InsufficientBalance, LedgerConflict, MmkLedger, PurchaseTooSmall, RateChanged
from ..mmk_payout import FundingWalletUnavailable, funding_address
from ..store_controls import read_store_controls
from ..telegram_initdata import verified_mini_app_user_id
from ..ton_checkout import mainnet_address

router = APIRouter()
MmkAmount = Annotated[int, Field(strict=True, ge=1, le=MAX_MMK)]
TelegramId = Annotated[str, Path(pattern=r"^[1-9][0-9]{0,19}$")]


class Purchase(BaseModel):
    model_config = ConfigDict(extra="forbid")
    request_id: UUID4
    amount_mmk: MmkAmount
    expected_rate_mmk_per_ton: Annotated[int, Field(strict=True, ge=10, le=MAX_MMK)] | None = None
    wallet_address: str = Field(max_length=67)


class Adjustment(BaseModel):
    model_config = ConfigDict(extra="forbid")
    request_id: UUID4
    operation: Literal["credit", "debit"]
    amount_mmk: MmkAmount
    reason: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=180)]


class TonRate(BaseModel):
    model_config = ConfigDict(extra="forbid")
    rate_mmk_per_ton: Annotated[int, Field(strict=True, ge=10, le=MAX_MMK)]


def _buyer(request):
    user_id = verified_mini_app_user_id(request.headers.get("x-telegram-init-data", ""), bot_token=config.BOT_TOKEN)
    if not user_id:
        raise HTTPException(401, "Reopen the Mini App to continue")
    return user_id


def _enabled(session):
    store = read_store_controls(session)
    return store["checkout_enabled"] and store["ton_enabled"]


def _entry(row, *, owner=False):
    keys = ("kind", "delta_mmk", "balance_after_mmk", "created_at", "status", "amount_nano",
            "destination", "waiting_funds", "tx_hash", "transfer_ref", "refund_reason", "rate_mmk_per_ton")
    if owner:
        keys += ("reason", "actor", "sender")
    return {"id": row["_id"], **{key: row[key] for key in keys if key in row}}


def _view(ledger, user_id, *, owner=False):
    account, entries = ledger.overview(user_id)
    rate = ledger.get_rate()
    return {"balance_mmk": account.get("balance", 0), "pending_purchase": account.get("pending_purchase"),
            "rate_mmk_per_ton": rate, "min_purchase_mmk": (rate + 9) // 10,
            "entries": [_entry(row, owner=owner) for row in entries]}


def _no_store(body):
    return JSONResponse(jsonable_encoder(body), headers={"Cache-Control": "no-store"})


def _conflict(exc):
    if isinstance(exc, RateChanged):
        return HTTPException(409, "ton_rate_changed")
    if isinstance(exc, PurchaseTooSmall):
        return HTTPException(422, "ton_amount_too_small")
    if isinstance(exc, InsufficientBalance):
        return HTTPException(409, "insufficient_balance")
    return HTTPException(409, "ledger_conflict")


@router.get("/api/mmk")
def mmk_balance(request: Request):
    user_id = _buyer(request)
    with SessionLocal() as session:
        result = _view(MmkLedger(session.database), user_id)
        issue = None
        if not _enabled(session):
            issue = "store_disabled"
        else:
            try:
                funding_address()
            except FundingWalletUnavailable as exc:
                issue = exc.code
            except (ValueError, RuntimeError):
                issue = "wallet_configuration_invalid"
        result["purchase_available"] = issue is None
        if issue and user_id == config.TG_OWNER_ID:
            result["purchase_unavailable_reason"] = issue
    return _no_store(result)


@router.post("/api/mmk/purchases")
def buy_ton(request: Request, purchase: Purchase):
    user_id = _buyer(request)
    try:
        destination = mainnet_address(purchase.wallet_address)
    except ValueError as exc:
        raise HTTPException(422, "invalid_wallet") from exc
    with SessionLocal() as session:
        if not _enabled(session):
            raise HTTPException(503, "purchase_unavailable")
        try:
            sender = funding_address()
        except (ValueError, RuntimeError) as exc:
            raise HTTPException(503, "purchase_unavailable") from exc
        if destination == sender:
            raise HTTPException(422, "invalid_wallet")
        ledger = MmkLedger(session.database)
        try:
            entry = ledger.purchase(user_id, purchase.amount_mmk, destination, sender, str(purchase.request_id),
                                    expected_rate=purchase.expected_rate_mmk_per_ton)
        except LedgerConflict as exc:
            raise _conflict(exc) from exc
        return _no_store(_entry(entry))


@router.get("/admin/mmk-rate")
def owner_get_ton_rate(request: Request):
    admin_auth.require_owner(request)
    with SessionLocal() as session:
        return _no_store({"rate_mmk_per_ton": MmkLedger(session.database).get_rate()})


@router.post("/admin/mmk-rate")
def owner_set_ton_rate(request: Request, rate: TonRate):
    admin_auth.require_owner(request)
    with SessionLocal() as session:
        MmkLedger(session.database).set_rate(rate.rate_mmk_per_ton, config.TG_OWNER_ID)
    return _no_store({"rate_mmk_per_ton": rate.rate_mmk_per_ton})


@router.get("/admin/mmk/{user_id}")
def owner_balance(request: Request, user_id: TelegramId):
    admin_auth.require_owner(request)
    with SessionLocal() as session:
        return _no_store(_view(MmkLedger(session.database), user_id, owner=True))


@router.post("/admin/mmk/{user_id}/adjust")
def owner_adjust(request: Request, user_id: TelegramId, adjustment: Adjustment):
    admin_auth.require_owner(request)
    delta = adjustment.amount_mmk if adjustment.operation == "credit" else -adjustment.amount_mmk
    with SessionLocal() as session:
        ledger = MmkLedger(session.database)
        try:
            ledger.adjust(user_id, delta, adjustment.reason, config.TG_OWNER_ID, str(adjustment.request_id))
        except LedgerConflict as exc:
            raise _conflict(exc) from exc
        return _no_store(_view(ledger, user_id, owner=True))


@router.post("/admin/mmk/purchases/{purchase_id}/cancel")
def owner_cancel(request: Request, purchase_id: Annotated[str, Path(max_length=70)]):
    admin_auth.require_owner(request)
    with SessionLocal() as session:
        ledger = MmkLedger(session.database)
        try:
            row = ledger.cancel_queued(purchase_id, config.TG_OWNER_ID)
        except LedgerConflict as exc:
            raise _conflict(exc) from exc
        return _no_store(_view(ledger, row["user_id"], owner=True))

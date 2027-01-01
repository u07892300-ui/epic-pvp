"""Send and reconcile MMK-funded TON purchases from the shop wallet."""
import asyncio
import logging
import os
from datetime import timedelta

from .fragment import send_from_owner_wallet, validate_fragment_funding_wallet
from .mmk_ledger import MmkLedger
from .owner_wallet_config import owner_wallet_address_setting, uses_ton_wallet_settings
from .ton_checkout import (
    active_wallet_balance, find_finalized_transfer, mainnet_address,
    owner_wallet_lock, transfer_comment, wallet_destination,
)
from .utils import now_msk

logger = logging.getLogger("mmk-payout")
FEE_RESERVE_NANO = 50_000_000


class FundingWalletUnavailable(ValueError):
    def __init__(self, code: str):
        super().__init__(code)
        self.code = code


def funding_address() -> str:
    raw = owner_wallet_address_setting()
    if not raw:
        raise FundingWalletUnavailable("wallet_address_missing")
    try:
        address = mainnet_address(raw)
    except ValueError:
        raise FundingWalletUnavailable("wallet_address_invalid") from None
    if uses_ton_wallet_settings() and not (os.getenv("TON_WALLET_MNEMONICS") or "").strip():
        raise FundingWalletUnavailable("wallet_mnemonic_missing")
    validate_fragment_funding_wallet(address)
    return address


def payout_reference(transfer_ref: str) -> str:
    return f"MMK TON {transfer_ref}"


async def process_mmk_payout(db, base_url, api_key):
    ledger = MmkLedger(db)
    submitted = db.mmk_entries.find_one({"kind": "purchase", "status": "submitted"},
                                       sort=[("created_at", 1)])
    if submitted:
        try:
            tx_hash = await find_finalized_transfer(
                base_url, api_key, body_hash=transfer_comment(payout_reference(submitted["transfer_ref"]))[1],
                sender=submitted["sender"], recipient=submitted["destination"],
                amount_nano=submitted["amount_nano"], starts_at=submitted["submitted_at"],
            )
        except Exception:
            logger.warning("Could not reconcile MMK payout %s", submitted["_id"])
            tx_hash = None
        if tx_hash or now_msk() >= submitted["submitted_at"] + timedelta(minutes=15):
            if ledger.finish_transfer(submitted["_id"], tx_hash=tx_hash) and not tx_hash:
                logger.warning("MMK payout %s needs owner review", submitted["_id"])
        return

    async with owner_wallet_lock:
        if (db.orders.find_one({"status": "paid", "fragment_status": "submitted"}, {"_id": 1})
                or db.mmk_entries.find_one({"kind": "purchase", "status": "submitted"}, {"_id": 1})):
            return
        row = db.mmk_entries.find_one({"kind": "purchase", "status": "queued"}, sort=[("created_at", 1)])
        if not row:
            return
        try:
            if funding_address() != row["sender"]:
                return  # A queued purchase stays refundable if the owner wallet changes.
            balance = await active_wallet_balance(base_url, api_key, row["sender"])
        except Exception:
            logger.warning("MMK payout funding wallet unavailable for %s", row["_id"])
            return
        amount = int(row["amount_nano"])
        if balance < amount + FEE_RESERVE_NANO:
            db.mmk_entries.update_one({"_id": row["_id"], "status": "queued"}, {"$set": {"waiting_funds": True}})
            return
        claimed = ledger.start_transfer(row["_id"])
        if not claimed:
            return

        # The durable submitted state is written before any broadcast.
        # A timeout or ambiguous response is reconciled using the memo, never sent again.
        try:
            await asyncio.wait_for(send_from_owner_wallet(
                claimed["sender"], wallet_destination(claimed["destination"]), amount,
                payout_reference(claimed["transfer_ref"]),
            ), timeout=30)
        except Exception:
            logger.warning("MMK payout broadcast outcome unknown for %s", claimed["_id"])

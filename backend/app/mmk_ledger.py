"""Whole-kyat balances with a transactional ledger and durable TON purchases."""
from datetime import timedelta
from uuid import uuid4

from pymongo import ReturnDocument
from pymongo.errors import DuplicateKeyError
from pymongo.read_concern import ReadConcern
from pymongo.write_concern import WriteConcern

from .utils import now_msk

MMK_PER_TON = 4300
MIN_PURCHASE_MMK = (MMK_PER_TON + 9) // 10
QUEUE_TIMEOUT = timedelta(minutes=1)
NANOTON = 10**9
MAX_MMK = 1_000_000_000


class LedgerConflict(Exception):
    pass


class InsufficientBalance(LedgerConflict):
    pass


class RateChanged(LedgerConflict):
    pass


class PurchaseTooSmall(LedgerConflict):
    pass


def purchase_nano(amount_mmk: int, rate: int = MMK_PER_TON) -> int:
    return amount_mmk * NANOTON // rate


class MmkLedger:
    def __init__(self, db):
        self.db = db

    def _transaction(self, action):
        with self.db.client.start_session() as session:
            return session.with_transaction(action, read_concern=ReadConcern("snapshot"),
                                            write_concern=WriteConcern("majority"))

    def overview(self, user_id):
        # A snapshot keeps the displayed balance and history consistent during concurrent writes.
        def read(session):
            account = self.db.mmk_accounts.find_one({"_id": user_id}, session=session) or {}
            entries = list(self.db.mmk_entries.find({"user_id": user_id}, session=session)
                           .sort([("created_at", -1), ("_id", -1)]).limit(20))
            pending = account.get("pending_purchase")
            if pending and not any(row["_id"] == pending for row in entries):
                purchase = self.db.mmk_entries.find_one({"_id": pending, "user_id": user_id}, session=session)
                if purchase:
                    entries.insert(0, purchase)
            return account, entries
        return self._transaction(read)

    def _init_account(self, user_id):
        try:
            self.db.mmk_accounts.update_one({"_id": user_id}, {"$setOnInsert": {"balance": 0}}, upsert=True)
        except DuplicateKeyError:
            # Another request created this zero-balance account.
            pass

    def _init_rate(self):
        try:
            self.db.mmk_config.update_one(
                {"_id": "ton_rate"}, {"$setOnInsert": {"rate": MMK_PER_TON}}, upsert=True,
            )
        except DuplicateKeyError:
            pass

    def get_rate(self):
        row = self.db.mmk_config.find_one({"_id": "ton_rate"})
        return row["rate"] if row else MMK_PER_TON

    def set_rate(self, rate, actor):
        self.db.mmk_config.update_one(
            {"_id": "ton_rate"}, {"$set": {"rate": rate, "updated_by": actor, "updated_at": now_msk()}},
            upsert=True,
        )

    def _post(self, entry, *, purchase=False, expected_rate=None):
        user_id, delta = entry["user_id"], entry["delta_mmk"]
        self._init_account(user_id)
        if purchase:
            self._init_rate()
        transfer_ref = str(uuid4()) if purchase else None

        def post(session):
            prior = self.db.mmk_entries.find_one({"_id": entry["_id"]}, session=session)
            if prior:
                if any(prior.get(k) != v for k, v in entry.items() if k not in ("status", "sender")):
                    raise LedgerConflict("Request ID already used for different details")
                if purchase and expected_rate is not None and (
                    prior.get("rate_mmk_per_ton", expected_rate) != expected_rate
                    or prior.get("amount_nano") != str(purchase_nano(-entry["delta_mmk"], expected_rate))
                ):
                    raise LedgerConflict("Request ID already used for different details")
                return prior
            if purchase:
                if expected_rate is None:
                    raise RateChanged("Confirm the current TON rate")
                # This write serializes rate changes and purchases within MongoDB transactions.
                matched = self.db.mmk_config.update_one(
                    {"_id": "ton_rate", "rate": expected_rate}, {"$inc": {"purchase_count": 1}}, session=session,
                )
                if not matched.matched_count:
                    raise RateChanged("TON rate changed")
                if -delta < (expected_rate + 9) // 10:
                    raise PurchaseTooSmall("TON purchases must be at least 0.1 TON")
            current = self.db.mmk_accounts.find_one({"_id": user_id}, session=session)
            reserved = current.get("pending_purchase_mmk", 0)
            conditions = {"_id": user_id, "balance": {"$gte": max(0, -delta), "$lte": MAX_MMK - reserved - max(0, delta)}}
            update = {"$inc": {"balance": delta}}
            if purchase:
                conditions["pending_purchase"] = None
                update["$set"] = {"pending_purchase": entry["_id"], "pending_purchase_mmk": -delta}
            account = self.db.mmk_accounts.find_one_and_update(
                conditions, update, return_document=ReturnDocument.AFTER, session=session,
            )
            if not account:
                account = self.db.mmk_accounts.find_one({"_id": user_id}, session=session)
                if account["balance"] + delta < 0:
                    raise InsufficientBalance("Insufficient MMK balance")
                raise LedgerConflict("Balance limit reached or a TON purchase is already pending")
            row = {**entry, "created_at": now_msk(), "balance_after_mmk": account["balance"]}
            if transfer_ref:
                row["transfer_ref"] = transfer_ref
                row["rate_mmk_per_ton"] = expected_rate
                row["amount_nano"] = str(purchase_nano(-delta, expected_rate))
            self.db.mmk_entries.insert_one(row, session=session)
            return row

        return self._transaction(post)

    def adjust(self, user_id, delta, reason, actor, request_id):
        return self._post({"_id": f"adjust:{user_id}:{request_id}", "user_id": user_id,
                           "kind": "adjustment", "delta_mmk": delta, "reason": reason, "actor": actor})

    def purchase(self, user_id, amount, destination, sender, request_id, expected_rate=MMK_PER_TON):
        return self._post({"_id": f"ton:{user_id}:{request_id}", "user_id": user_id, "kind": "purchase",
                           "delta_mmk": -amount, "destination": destination, "sender": sender,
                           "status": "queued"}, purchase=True, expected_rate=expected_rate)

    def start_transfer(self, purchase_id):
        now = now_msk()
        try:
            return self.db.mmk_entries.find_one_and_update(
                {"_id": purchase_id, "kind": "purchase", "status": "queued",
                 "created_at": {"$gt": now - QUEUE_TIMEOUT}},
                {"$set": {"status": "submitted", "submitted_at": now}, "$unset": {"waiting_funds": ""}},
                return_document=ReturnDocument.AFTER,
            )
        except DuplicateKeyError:
            return None

    def finish_transfer(self, purchase_id, *, tx_hash=None):
        status = "sent" if tx_hash else "review"

        def finish(session):
            row = self.db.mmk_entries.find_one_and_update(
                {"_id": purchase_id, "kind": "purchase", "status": "submitted"},
                {"$set": {"status": status, "tx_hash": tx_hash, "finished_at": now_msk()}},
                return_document=ReturnDocument.AFTER, session=session,
            )
            if row:
                self._clear_pending(row, session)
            return row

        return self._transaction(finish)

    def expire_queued(self):
        cutoff = now_msk() - QUEUE_TIMEOUT
        expired = self.db.mmk_entries.find(
            {"kind": "purchase", "status": "queued", "created_at": {"$lte": cutoff}}, {"_id": 1},
        ).sort("created_at", 1).limit(100)
        for row in expired:
            self.cancel_queued(row["_id"], "system:queue_timeout", expired_before=cutoff)

    def cancel_queued(self, purchase_id, actor, *, expired_before=None):
        query = {"_id": purchase_id, "kind": "purchase", "status": "queued"}
        fields = {"status": "refunded", "finished_at": now_msk()}
        if expired_before is not None:
            query["created_at"] = {"$lte": expired_before}
            fields["refund_reason"] = "queue_timeout"

        def cancel(session):
            row = self.db.mmk_entries.find_one_and_update(
                query, {"$set": fields, "$unset": {"waiting_funds": ""}},
                return_document=ReturnDocument.AFTER, session=session,
            )
            if not row:
                if expired_before is not None:
                    return None  # Another worker or the owner handled this order first.
                prior = self.db.mmk_entries.find_one({"_id": purchase_id, "kind": "purchase"}, session=session)
                if prior and prior["status"] == "refunded":
                    return prior
                raise LedgerConflict("Only a queued TON purchase can be refunded")
            amount = -row["delta_mmk"]
            account = self.db.mmk_accounts.find_one_and_update(
                {"_id": row["user_id"], "pending_purchase": purchase_id, "balance": {"$lte": MAX_MMK - amount}},
                {"$inc": {"balance": amount}, "$unset": {"pending_purchase": "", "pending_purchase_mmk": ""}},
                return_document=ReturnDocument.AFTER, session=session,
            )
            if not account:
                raise LedgerConflict("Cannot restore balance; check the account limit")
            self.db.mmk_entries.insert_one(
                {"_id": f"refund:{purchase_id}", "user_id": row["user_id"], "kind": "refund", "actor": actor,
                 "delta_mmk": amount, "balance_after_mmk": account["balance"], "created_at": now_msk()},
                session=session,
            )
            return row

        return self._transaction(cancel)

    def _clear_pending(self, row, session):
        self.db.mmk_accounts.update_one(
            {"_id": row["user_id"], "pending_purchase": row["_id"]},
            {"$unset": {"pending_purchase": "", "pending_purchase_mmk": ""}},
            session=session,
        )

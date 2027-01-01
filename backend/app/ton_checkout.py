"""TON Connect transfer references and finalized TON Center payment matching."""
import asyncio
import base64
import time
from datetime import datetime

import httpx
from tonsdk.boc import begin_cell
from tonsdk.utils import Address, InvalidAddressError

_indexer_lock = asyncio.Lock()
_next_indexer_request = 0.0
owner_wallet_lock = asyncio.Lock()


async def _indexer_get(base_url: str, api_key: str | None, endpoint: str, params: dict):
    global _next_indexer_request
    headers = {"X-API-Key": api_key} if api_key else {}
    async with _indexer_lock:
        await asyncio.sleep(max(0.0, _next_indexer_request - time.monotonic()))
        async with httpx.AsyncClient(timeout=8, headers=headers) as client:
            _next_indexer_request = time.monotonic() + (0.2 if api_key else 1.1)
            response = await client.get(f"{base_url.rstrip('/')}/api/v3/{endpoint}", params=params)
            if response.status_code == 429:
                retry_after = response.headers.get("Retry-After", "")
                delay = min(30, max(2, int(retry_after))) if retry_after.isdecimal() and len(retry_after) < 6 else 2
                _next_indexer_request = time.monotonic() + delay
            response.raise_for_status()
            return response.json()


async def active_wallet_balance(base_url: str, api_key: str | None, address: str) -> int:
    data = await _indexer_get(base_url, api_key, "walletStates", {"address": address})
    for row in data["wallets"]:
        if (mainnet_address(row["address"]) == address and row["status"] == "active"
                and row["is_wallet"] is True and not row.get("suspended")):
            return int(row["balance"])
    return 0

def mainnet_address(value: str) -> str:
    if not isinstance(value, str) or not 1 <= len(value) <= 67:
        raise ValueError("Invalid TON wallet address")
    try:
        address = Address(value)
        if address.is_test_only or len(address.hash_part) != 32:
            raise ValueError("Invalid mainnet TON wallet address")
        return address.to_string(False)
    except (InvalidAddressError, ValueError, IndexError) as exc:
        raise ValueError("Invalid mainnet TON wallet address") from exc


def wallet_destination(value: str) -> str:
    return Address(mainnet_address(value)).to_string(True, True, False, False)


def transfer_comment(text: str) -> tuple[str, str]:
    cell = begin_cell().store_uint(0, 32).store_string(text).end_cell()
    return base64.b64encode(cell.to_boc(False)).decode("ascii"), base64.b64encode(cell.bytes_hash()).decode("ascii")


def order_transfer(order_id: str) -> tuple[str, str]:
    return transfer_comment(f"Stars order {order_id}")


async def find_finalized_transfer(
    base_url: str, api_key: str | None, *, body_hash: str, sender: str, recipient: str,
    amount_nano: str, starts_at: datetime, expires_at: datetime | None = None,
) -> str | None:
    data = await _indexer_get(base_url, api_key, "transactionsByMessage",
                              {"body_hash": body_hash, "direction": "in", "limit": 20})
    for tx in data["transactions"]:
        try:
            message = tx["in_msg"]
            description = tx["description"]
            # The live API uses text; the published schema also lists the numeric enum.
            if (tx["finality"] not in ("finalized", 2) or tx.get("emulated") or description["aborted"] is not False
                    or description.get("bounce") or message["bounced"] is not False
                    or message["message_content"]["hash"] != body_hash
                    or mainnet_address(tx["account"]) != recipient
                    or mainnet_address(message["source"]) != sender
                    or mainnet_address(message["destination"]) != recipient
                    or str(message["value"]) != amount_nano):
                continue
            timestamp = int(tx["now"])
            if timestamp < int(starts_at.timestamp()) or (expires_at and timestamp > int(expires_at.timestamp())):
                continue
            tx_hash = tx["hash"]
            if isinstance(tx_hash, str) and tx_hash:
                return tx_hash
        except (KeyError, ValueError, TypeError):
            continue
    return None

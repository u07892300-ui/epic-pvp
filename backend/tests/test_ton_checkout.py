import asyncio
import base64
from datetime import datetime, timedelta, timezone

import httpx
import pytest
from tonsdk.boc import Cell
from tonsdk.contract.wallet import Wallets, WalletVersionEnum
from tonsdk.utils import Address

from app import fragment, ton_checkout as ton


BUYER = "0:" + "b" * 64
OWNER = "0:" + "a" * 64
REFERENCE = "f6b0ac5f-d622-4110-8d4c-fe9cd8b02b82"


def test_transfer_payload_round_trips_with_library_and_rejects_testnet_address():
    payload, body_hash = ton.order_transfer(REFERENCE)
    cell = Cell.one_from_boc(base64.b64decode(payload))
    reader = cell.begin_parse()
    assert reader.read_uint(32) == 0
    assert reader.read_string() == f"Stars order {REFERENCE}"
    assert base64.b64encode(cell.bytes_hash()).decode() == body_hash
    assert ton.mainnet_address(ton.wallet_destination(OWNER)) == OWNER
    with pytest.raises(ValueError):
        ton.mainnet_address(Address(OWNER).to_string(True, True, False, True))


def test_fragment_funding_wallet_must_match_shop_wallet(monkeypatch):
    words, _, _, wallet = Wallets.create(WalletVersionEnum.v4r2, workchain=0)
    monkeypatch.setattr(fragment, "FRAGMENT_WALLET_MNEMONICS", " ".join(words))
    monkeypatch.setattr(fragment, "FRAGMENT_WALLET_VERSION", "v4r2")
    monkeypatch.setattr(fragment, "FRAGMENT_TESTNET", False)
    monkeypatch.setattr(fragment, "FRAGMENT_SEND_MODE", 1)
    fragment.validate_fragment_funding_wallet(wallet.address.to_string(False))
    with pytest.raises(ValueError):
        fragment.validate_fragment_funding_wallet(OWNER)


@pytest.mark.parametrize(
    "changes, accepted",
    [
        ({}, True),
        ({"finality": 2}, True),
        ({"finality": "pending"}, False),
        ({"finality": 1}, False),
        ({"emulated": True}, False),
        ({"description": {"aborted": True}}, False),
        ({"description": {"aborted": False, "bounce": {"type": "ok"}}}, False),
        ({"account": BUYER}, False),
        ({"now": 1001}, False),
        ({"now": 1599}, False),
        ({"in_msg.source": "0:" + "c" * 64}, False),
        ({"in_msg.destination": BUYER}, False),
        ({"in_msg.value": "1150000001"}, False),
        ({"in_msg.bounced": True}, False),
        ({"in_msg.message_content": {"hash": "unrelated"}}, False),
    ],
)
def test_finalized_transfer_requires_exact_order_details(monkeypatch, changes, accepted):
    _, body_hash = ton.order_transfer(REFERENCE)
    tx = {"account": OWNER, "finality": "finalized", "description": {"aborted": False},
          "now": 1300, "hash": "synthetic-transaction",
          "in_msg": {"source": BUYER, "destination": OWNER, "value": "1150000000",
                     "bounced": False, "message_content": {"hash": body_hash}}}
    for field, value in changes.items():
        if field.startswith("in_msg."):
            tx["in_msg"][field.removeprefix("in_msg.")] = value
        else:
            tx[field] = value

    def respond(request):
        assert request.url.path == "/api/v3/transactionsByMessage"
        assert request.url.params["body_hash"] == body_hash
        assert request.url.params["direction"] == "in"
        return httpx.Response(200, json={"transactions": [tx]})

    real_client = httpx.AsyncClient
    monkeypatch.setattr(ton, "_next_indexer_request", 0.0)
    monkeypatch.setattr(ton.httpx, "AsyncClient",
                        lambda **kw: real_client(**kw, transport=httpx.MockTransport(respond)))
    start = datetime.fromtimestamp(1100, tz=timezone.utc)
    result = asyncio.run(ton.find_finalized_transfer(
        "https://indexer.example", None, body_hash=body_hash, sender=BUYER, recipient=OWNER,
        amount_nano="1150000000", starts_at=start, expires_at=start + timedelta(seconds=450),
    ))
    assert result == ("synthetic-transaction" if accepted else None)

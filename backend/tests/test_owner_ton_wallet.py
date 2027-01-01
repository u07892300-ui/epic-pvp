import asyncio
from unittest.mock import AsyncMock

import pytest
from ton_core import ContractState, cell_to_b64, to_cell
from ton_core.contrib.messages import MessageAny
from ton_core.contrib.contracts.wallet.tlb import OutActionSendMsg
from tonutils.types import ContractInfo
from tonsdk.contract.wallet import Wallets, WalletVersionEnum

from app import fragment, mmk_payout, store_controls
from app.ton_checkout import transfer_comment


@pytest.fixture
def new_wallet_env(monkeypatch):
    for key in ("TON_WALLET_MNEMONICS", "TON_WALLET_ADDRESS", "TONCONNECT_WALLET_ADDRESS",
                "FRAGMENT_COOKIES", "FRAGMENT_COOKIES_JSON", "FRAGMENT_COOKIE_STEL_DT",
                "FRAGMENT_COOKIE_STEL_SSID", "FRAGMENT_COOKIE_STEL_TOKEN", "FRAGMENT_COOKIE_STEL_TON_TOKEN"):
        monkeypatch.delenv(key, raising=False)
    monkeypatch.setattr(fragment, "FRAGMENT_TESTNET", True)
    monkeypatch.setattr(fragment, "FRAGMENT_SEND_MODE", 0)
    fragment._match_wallet_version.cache_clear()
    yield monkeypatch
    fragment._match_wallet_version.cache_clear()


@pytest.mark.parametrize("version", [WalletVersionEnum.v3r2, WalletVersionEnum.v4r2])
def test_ton_payout_uses_mnemonic_and_address_without_fragment(new_wallet_env, version):
    words, _, _, wallet = Wallets.create(version, workchain=0)
    address = wallet.address.to_string(False)
    new_wallet_env.setenv("TON_WALLET_MNEMONICS", " ".join(words))
    new_wallet_env.setenv("TON_WALLET_ADDRESS", address)
    assert mmk_payout.funding_address() == address
    assert fragment._wallet_version(words) == version.value
    assert not fragment._wallet_testnet()
    assert fragment._wallet_send_mode() == 1
    assert not store_controls.payment_capabilities()["stars_delivery"]
    new_wallet_env.setenv("FRAGMENT_COOKIES", '{"stel_ssid":"fixture"}')
    assert store_controls.payment_capabilities()["stars_delivery"]


def test_ton_wallet_requires_matching_address_and_both_settings(new_wallet_env):
    words, _, _, wallet = Wallets.create(WalletVersionEnum.v4r2, workchain=0)
    address = wallet.address.to_string(False)
    new_wallet_env.setenv("TON_WALLET_MNEMONICS", " ".join(words))
    new_wallet_env.setenv("TONCONNECT_WALLET_ADDRESS", address)
    with pytest.raises(ValueError):
        mmk_payout.funding_address()
    new_wallet_env.setenv("TON_WALLET_ADDRESS", "0:" + "a" * 64)
    with pytest.raises(ValueError, match="does not match"):
        mmk_payout.funding_address()
    new_wallet_env.setenv("TON_WALLET_ADDRESS", address)
    new_wallet_env.setenv("TON_WALLET_MNEMONICS", "invalid mnemonic")
    with pytest.raises(ValueError, match="Invalid owner wallet mnemonic"):
        mmk_payout.funding_address()


def test_new_ton_wallet_drives_the_real_transfer_adapter(new_wallet_env):
    words, _, _, wallet = Wallets.create(WalletVersionEnum.v3r2, workchain=0)
    address = wallet.address.to_string(False)
    new_wallet_env.setenv("TON_WALLET_MNEMONICS", " ".join(words))
    new_wallet_env.setenv("TON_WALLET_ADDRESS", address)
    transfer = AsyncMock(return_value=200)
    seen = {}

    def provider(**kwargs):
        seen["provider"] = kwargs
        return object()

    def wallet_factory(**kwargs):
        seen["wallet"] = kwargs
        return type("WalletStub", (), {"transfer_ton": transfer})()

    new_wallet_env.setattr(fragment, "TonCenterClient", provider)
    new_wallet_env.setattr(fragment, "Wallet", wallet_factory)
    assert asyncio.run(fragment.send_from_owner_wallet(address, "recipient", 1_000_000_000, "reference"))
    assert seen["provider"]["testnet"] is False
    assert seen["wallet"]["version"] == "v3r2"
    assert transfer.await_args.kwargs["send_mode"] == 1
    assert transfer.await_args.kwargs["amount"] == 1


def test_legacy_fragment_settings_remain_supported(new_wallet_env):
    words, _, _, wallet = Wallets.create(WalletVersionEnum.v4r2, workchain=0)
    address = wallet.address.to_string(False)
    new_wallet_env.setattr(fragment, "FRAGMENT_WALLET_MNEMONICS", " ".join(words))
    new_wallet_env.setattr(fragment, "FRAGMENT_WALLET_VERSION", "v4r2")
    new_wallet_env.setattr(fragment, "FRAGMENT_TESTNET", False)
    new_wallet_env.setattr(fragment, "FRAGMENT_SEND_MODE", 1)
    new_wallet_env.setenv("TONCONNECT_WALLET_ADDRESS", address)
    assert mmk_payout.funding_address() == address


def test_w5_payout_broadcast_carries_exact_amount_destination_and_reference(new_wallet_env):
    client = fragment._w5_client()
    wallet, public_key, _, words = fragment.WalletV5R1.create(client)
    address = wallet.address.to_str(is_user_friendly=False)
    new_wallet_env.setenv("TON_WALLET_MNEMONICS", " ".join(words))
    new_wallet_env.setenv("TON_WALLET_ADDRESS", wallet.address.to_str())
    assert mmk_payout.funding_address() == address
    with pytest.raises(ValueError, match="must match"):
        fragment.validate_fragment_funding_wallet("0:" + "a" * 64)
    assert fragment._get_public_key_hex(words, "v5r1") == public_key.as_hex

    new_wallet_env.setattr(fragment, "_w5_client", lambda: client)
    new_wallet_env.setattr(client, "get_info", AsyncMock(return_value=ContractInfo(
        state=ContractState.ACTIVE, data_raw=cell_to_b64(wallet.state_init.data),
    )))
    request = AsyncMock()
    new_wallet_env.setattr(client.provider, "send_http_request", request)
    recipient, memo = "0:" + "b" * 64, "MMK TON test-reference"
    assert asyncio.run(fragment.send_from_owner_wallet(address, recipient, 999_999_999, memo))
    request.assert_awaited_once()
    assert request.await_args.args == ("POST", "/sendBoc")
    external = MessageAny.deserialize(to_cell(request.await_args.kwargs["json_data"]["boc"]).begin_parse())
    assert external.info.dest == wallet.address
    action_slice = external.body.refs[0].begin_parse()
    action_slice.load_ref()  # Preceding out-list link.
    output = OutActionSendMsg.deserialize(action_slice).message
    assert output.send_mode == 3
    assert output.message.info.dest.to_str(is_user_friendly=False) == recipient
    assert output.message.info.value.grams == 999_999_999
    assert output.message.body.hash == to_cell(transfer_comment(memo)[0]).hash

import asyncio
from unittest.mock import AsyncMock

import pytest
from tonsdk.contract.wallet import Wallets, WalletVersionEnum

from app import fragment, mmk_payout, store_controls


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

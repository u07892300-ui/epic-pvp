"""Owner wallet environment settings, with legacy settings retained."""
import os


def uses_ton_wallet_settings() -> bool:
    return bool((os.getenv("TON_WALLET_MNEMONICS") or "").strip()
                or (os.getenv("TON_WALLET_ADDRESS") or "").strip())


def owner_wallet_address_setting() -> str | None:
    if uses_ton_wallet_settings():
        return (os.getenv("TON_WALLET_ADDRESS") or "").strip() or None
    return os.getenv("TONCONNECT_WALLET_ADDRESS")


def owner_wallet_mnemonic_setting() -> str | None:
    if uses_ton_wallet_settings():
        return (os.getenv("TON_WALLET_MNEMONICS") or "").strip() or None
    return os.getenv("FRAGMENT_WALLET_MNEMONICS")

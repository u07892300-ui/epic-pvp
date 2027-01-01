"""Runtime shop settings shared by checkout, customer UI, and the owner panel."""
import json
import os
import re
from pathlib import Path
from typing import Literal

from fastapi import HTTPException
from pydantic import BaseModel, ConfigDict, HttpUrl, StrictBool, field_validator

from .config import TG_CHANNEL_URL, TG_SUPPORT_URL
from .models import AdminSetting
from .owner_wallet_config import owner_wallet_address_setting, owner_wallet_mnemonic_setting, uses_ton_wallet_settings
from .utils import now_msk

STORE_CONTROLS_KEY = "STORE_CONTROLS"
DEFAULTS = {
    "checkout_enabled": True,
    "stars_enabled": True,
    "gifts_enabled": True,
    "crypto_enabled": True,
    "platega_enabled": True,
    "ton_enabled": True,
    "stars_invoice_enabled": True,
    "support_url": TG_SUPPORT_URL,
    "channel_url": TG_CHANNEL_URL,
}


class StoreControlsUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    checkout_enabled: StrictBool | None = None
    stars_enabled: StrictBool | None = None
    gifts_enabled: StrictBool | None = None
    crypto_enabled: StrictBool | None = None
    platega_enabled: StrictBool | None = None
    ton_enabled: StrictBool | None = None
    stars_invoice_enabled: StrictBool | None = None
    support_url: HttpUrl | Literal[""] | None = None
    channel_url: HttpUrl | Literal[""] | None = None

    @field_validator("support_url", "channel_url")
    @classmethod
    def validate_contact_url(cls, url):
        if url and (url.scheme != "https" or url.username or url.password):
            raise ValueError("Use an HTTPS link without credentials")
        return url


def read_store_controls(db):
    row = db.query(AdminSetting).filter(AdminSetting.key == STORE_CONTROLS_KEY).first()
    overrides = StoreControlsUpdate.model_validate_json(row.value).model_dump(mode="json", exclude_none=True) if row else {}
    return {**DEFAULTS, **overrides}


def update_store_controls(db, payload: StoreControlsUpdate):
    row = db.query(AdminSetting).filter(AdminSetting.key == STORE_CONTROLS_KEY).first()
    overrides = json.loads(row.value) if row else {}
    overrides.update(payload.model_dump(mode="json", exclude_none=True))
    value = json.dumps(overrides)
    if row:
        row.value = value
        row.updated_at = now_msk()
    else:
        db.add(AdminSetting(key=STORE_CONTROLS_KEY, value=value))
    db.commit()
    return {**DEFAULTS, **overrides}


def payment_capabilities():
    """Report configured prerequisites without exposing their values."""
    env = os.environ
    words = (owner_wallet_mnemonic_setting() or "").split()
    wallet = len(words) in (12, 24) and not any(re.fullmatch(r"word[0-9]+", word) for word in words)
    if uses_ton_wallet_settings():
        wallet = wallet and bool(owner_wallet_address_setting())
    cookie_file = (env.get("FRAGMENT_COOKIES_JSON") or "").strip()
    if cookie_file:
        cookies = Path(cookie_file).is_file()
    else:
        cookies = bool(
            env.get("FRAGMENT_COOKIES")
            or any(env.get(key) for key in (
                "FRAGMENT_COOKIE_STEL_DT", "FRAGMENT_COOKIE_STEL_SSID",
                "FRAGMENT_COOKIE_STEL_TOKEN", "FRAGMENT_COOKIE_STEL_TON_TOKEN",
            ))
        )

    session = (env.get("PYROFORK_SESSION") or "example.session").strip()
    session_path = Path(session)
    if not session_path.is_absolute() and session_path.parent == Path("."):
        session_path = Path(env.get("PYROFORK_SESSION_DIR") or "/tmp/pyrofork_sessions") / session_path
    if session_path.suffix != ".session":
        session_path = session_path.with_name(session_path.name + ".session")
    gift_sender = bool(
        (env.get("PYROFORK_API_ID") or "").isdigit()
        and env.get("PYROFORK_API_HASH")
        and (env.get("PYROFORK_SESSION_STRING") or session_path.is_file())
    )
    return {
        "stars_delivery": bool(wallet and cookies),
        "gift_delivery": gift_sender,
        "crypto_enabled": bool(env.get("CRYPTOBOT_TOKEN")),
        "platega_enabled": bool(env.get("PLATEGA_MERCHANT_ID") and env.get("PLATEGA_SECRET")),
        "ton_enabled": bool(owner_wallet_address_setting()),
        "stars_invoice_enabled": bool(env.get("BOT_TOKEN")),
    }


def require_checkout(db, product: str, method: str):
    settings = read_store_controls(db)
    product_enabled = {
        "stars": settings["stars_enabled"],
        "gift": settings["gifts_enabled"],
    }.get(product, True)
    if not (settings["checkout_enabled"] and product_enabled and settings[method]):
        raise HTTPException(status_code=503, detail="Checkout unavailable for this product or payment method")

    capabilities = payment_capabilities()
    delivery_ready = {
        "stars": capabilities["stars_delivery"],
        "gift": capabilities["gift_delivery"],
        "premium": capabilities["gift_delivery"],
    }.get(product, True)
    if not (delivery_ready and capabilities[method]):
        raise HTTPException(status_code=503, detail="Payment or delivery provider is not configured")

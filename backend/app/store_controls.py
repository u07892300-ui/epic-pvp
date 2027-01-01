"""Runtime shop settings shared by checkout, customer UI, and the owner panel."""
import json
from typing import Literal

from fastapi import HTTPException
from pydantic import BaseModel, ConfigDict, HttpUrl, StrictBool, field_validator

from .config import TG_CHANNEL_URL, TG_SUPPORT_URL
from .models import AdminSetting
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


def require_checkout(db, product: str, method: str):
    settings = read_store_controls(db)
    product_enabled = {
        "stars": settings["stars_enabled"],
        "gift": settings["gifts_enabled"],
    }.get(product, True)
    if not (settings["checkout_enabled"] and product_enabled and settings[method]):
        raise HTTPException(status_code=503, detail="Checkout unavailable for this product or payment method")

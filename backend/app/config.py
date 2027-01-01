import os
from zoneinfo import ZoneInfo

from dotenv import load_dotenv

load_dotenv()

MSK = ZoneInfo("Europe/Moscow")

ADMIN_CHAT_IDS = {item.strip() for item in (os.getenv("ADMIN_CHAT_ID") or "").split(",") if item.strip()}
TG_OWNER_ID = os.getenv("TG_OWNER_ID", "").strip()
if TG_OWNER_ID:
    if not TG_OWNER_ID.isascii() or not TG_OWNER_ID.isdecimal() or TG_OWNER_ID.startswith("0"):
        raise ValueError("TG_OWNER_ID must be a positive numeric Telegram user ID")
    ADMIN_CHAT_IDS.add(TG_OWNER_ID)

TG_BOT_USERNAME = (os.getenv("TG_BOT_USERNAME") or "").strip().lstrip("@")
TG_MINI_APP_SHORT_NAME = (os.getenv("TG_MINI_APP_SHORT_NAME") or "app").strip()
TG_CHANNEL_URL = os.getenv("TG_CHANNEL_URL", "").strip()
TG_SUPPORT_URL = os.getenv("TG_SUPPORT_URL", "").strip()


def bot_link():
    return f"https://t.me/{TG_BOT_USERNAME}" if TG_BOT_USERNAME else ""


def mini_app_link():
    link = bot_link()
    return f"{link}/{TG_MINI_APP_SHORT_NAME}" if link else ""


def set_bot_username(username: str):
    global TG_BOT_USERNAME
    TG_BOT_USERNAME = username.strip().lstrip("@")


def mini_app_url():
    explicit = (os.getenv("MINI_APP_URL") or "").strip()
    domain = (os.getenv("RAILWAY_PUBLIC_DOMAIN") or "").strip()
    return explicit or (f"https://{domain}" if domain else "")


REFERRAL_PERCENT = int(os.getenv("REFERRAL_PERCENT", "7"))
ADMIN_REPORT_TIME = os.getenv("ADMIN_REPORT_TIME", "00:00")
ADMIN_OTP_TTL_MIN = int(os.getenv("ADMIN_OTP_TTL_MIN", "5"))

STAR_COST_USD_PER_100 = float(os.getenv("STAR_COST_USD_PER_100", "1.5"))
STAR_COST_RATE_SOURCE = os.getenv("STAR_COST_RATE_SOURCE", "moex").lower()

API_AUTH_KEY = os.getenv("API_AUTH_KEY")
BOT_TOKEN = os.getenv("BOT_TOKEN")

import secrets
from dataclasses import dataclass
from datetime import datetime, timedelta

from fastapi import HTTPException, Request
from fastapi.responses import JSONResponse

from .admin_notify import notify_admin
from .config import ADMIN_CHAT_IDS, ADMIN_OTP_TTL_MIN
from .schemas import AdminOtpVerify
from .utils import now_msk

_otp_attempts = 0
_MAX_OTP_ATTEMPTS = 5
_otp_code: str | None = None
_otp_expires_at: datetime | None = None
@dataclass(frozen=True)
class AdminSession:
    expires_at: datetime
    owner: bool = False


_sessions: dict[str, AdminSession] = {}
COOKIE_NAME = "admin_otp"
OWNER_TTL_SECONDS = 3600
ADMIN_TTL_SECONDS = 12 * 3600


def active_session(token: str | None) -> AdminSession | None:
    if not token:
        return None
    session = _sessions.get(token)
    if session and session.expires_at <= now_msk():
        _sessions.pop(token, None)
        return None
    return session


def session_valid(token: str | None) -> bool:
    return active_session(token) is not None


def is_owner_session(request: Request) -> bool:
    session = active_session(request.cookies.get(COOKIE_NAME))
    return bool(session and session.owner)


def require_owner(request: Request) -> None:
    require_admin(request)
    if not is_owner_session(request):
        raise HTTPException(status_code=403, detail="Open the Mini App as the owner")


def set_session(*, owner: bool = False) -> str:
    now = now_msk()
    for token in [token for token, session in _sessions.items() if session.expires_at <= now]:
        _sessions.pop(token, None)
    token = secrets.token_urlsafe(24)
    ttl = OWNER_TTL_SECONDS if owner else ADMIN_TTL_SECONDS
    _sessions[token] = AdminSession(now + timedelta(seconds=ttl), owner=owner)
    return token


def session_response(*, owner: bool = False) -> JSONResponse:
    response = JSONResponse({"status": "ok"}, headers={"Cache-Control": "no-store"})
    response.set_cookie(
        COOKIE_NAME, set_session(owner=owner), httponly=True, secure=True,
        samesite="strict" if owner else "lax",
        max_age=OWNER_TTL_SECONDS if owner else ADMIN_TTL_SECONDS,
    )
    return response


def logout(request: Request) -> JSONResponse:
    _sessions.pop(request.cookies.get(COOKIE_NAME), None)
    response = JSONResponse({"status": "ok"}, headers={"Cache-Control": "no-store"})
    response.delete_cookie(COOKIE_NAME, secure=True, httponly=True)
    return response


async def send_otp() -> None:
    global _otp_code, _otp_expires_at, _otp_attempts
    _otp_attempts = 0
    _otp_code = f"{secrets.randbelow(1000000):06d}"
    _otp_expires_at = now_msk() + timedelta(minutes=ADMIN_OTP_TTL_MIN)
    await notify_admin(
        "🔐 Admin login code\n"
        f"Code: {_otp_code}\n"
        f"Valid: {ADMIN_OTP_TTL_MIN} min"
    )


def require_admin(request: Request) -> None:
    token = request.cookies.get(COOKIE_NAME)
    if not session_valid(token):
        raise HTTPException(status_code=401, detail="Admin OTP required")


async def otp_request() -> dict:
    if not ADMIN_CHAT_IDS:
        raise HTTPException(status_code=403, detail="Admins not configured")
    if _otp_expires_at and _otp_expires_at > now_msk():
        raise HTTPException(status_code=429, detail="OTP already sent")
    await send_otp()
    return {"status": "ok"}


async def otp_verify(payload: AdminOtpVerify) -> JSONResponse:
    global _otp_code, _otp_expires_at, _otp_attempts
    if not _otp_code or not _otp_expires_at:
        raise HTTPException(status_code=400, detail="OTP not requested")
    if _otp_expires_at <= now_msk():
        raise HTTPException(status_code=400, detail="OTP expired")
    if _otp_attempts >= _MAX_OTP_ATTEMPTS:
        raise HTTPException(status_code=429, detail="Too many attempts; wait for the code to expire")
    if payload.code.strip() != _otp_code:
        _otp_attempts += 1
        raise HTTPException(status_code=400, detail="Invalid code")

    _otp_code = None
    _otp_expires_at = None
    return session_response()

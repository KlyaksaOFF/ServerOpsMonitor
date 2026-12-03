import hashlib
import hmac
import time
from os import getenv
from typing import Annotated

from dotenv import load_dotenv
from fastapi import APIRouter, Depends, HTTPException, Request, Response

from repositories.admins import check_admin_user_id

load_dotenv()
BOT_TOKEN = getenv("BOT_TOKEN")
SESSION_COOKIE = "serverops_session"
SESSION_LIFETIME = 3600
router = APIRouter()


def sign_session(payload: str) -> str:
    return hmac.digest(BOT_TOKEN.encode(), b"serverops-session:" + payload.encode(), "sha256").hex()


async def add_cookie_user_login(user_id: int, response: Response, *, secure: bool):
    payload = f"{user_id}.{int(time.time()) + SESSION_LIFETIME}"
    response.set_cookie(
        key=SESSION_COOKIE,
        value=f"{payload}.{sign_session(payload)}",
        httponly=True,
        secure=secure,
        samesite="lax",
        max_age=SESSION_LIFETIME,
    )


async def require_user(request: Request) -> int:
    try:
        user, expiry, signature = request.cookies.get(SESSION_COOKIE, "").split(".")
        user_id, expires_at = int(user), int(expiry)
        if (
            BOT_TOKEN
            and user_id > 0
            and expires_at > time.time()
            and hmac.compare_digest(sign_session(f"{user}.{expiry}").encode(), signature.encode())
        ):
            return user_id
    except ValueError:
        pass
    raise HTTPException(status_code=401, detail="Sign in with Telegram")


CurrentUser = Annotated[int, Depends(require_user)]


async def require_admin(user_id: CurrentUser) -> int:
    if not await check_admin_user_id(user_id):
        raise HTTPException(status_code=403, detail="Administrator access required")
    return user_id


async def verify_telegram_data(user_data: dict):
    received_hash = user_data.get('hash')
    user_id = user_data.get('id')
    if (
        not BOT_TOKEN
        or not isinstance(received_hash, str)
        or type(user_id) is not int
        or user_id <= 0
    ):
        return False

    try:
        age = time.time() - int(user_data.get('auth_date'))
    except (TypeError, ValueError):
        return False
    if not 0 <= age < SESSION_LIFETIME:
        return False

    if any("\n" in str(value) or "\n" in key or "=" in key for key, value in user_data.items()):
        return False

    data_check_string = "\n".join(
        f"{key}={value}" for key, value in sorted(user_data.items()) if key != 'hash'
    )
    secret_key = hashlib.sha256(BOT_TOKEN.encode()).digest()
    expected_hash = hmac.new(secret_key, data_check_string.encode(), hashlib.sha256).hexdigest()
    return hmac.compare_digest(expected_hash.encode(), received_hash.encode())

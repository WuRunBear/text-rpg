import base64
import hashlib
import hmac
import json
from datetime import datetime, timedelta, timezone
from typing import Any

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from app.config import get_settings

_bearer = HTTPBearer(auto_error=False)


def _b64url(data: bytes) -> str:
    return base64.urlsafe_b64encode(data).rstrip(b"=").decode("ascii")


def _b64url_decode(data: str) -> bytes:
    padding = "=" * (-len(data) % 4)
    return base64.urlsafe_b64decode(data + padding)


def _sign(parts: str) -> str:
    settings = get_settings()
    return hmac.new(
        settings.jwt_secret.encode("utf-8"),
        parts.encode("utf-8"),
        hashlib.sha256,
    ).hexdigest()


def create_token(username: str) -> str:
    header = {"alg": "HS256", "typ": "JWT"}
    payload: dict[str, Any] = {
        "sub": username,
        "iat": datetime.now(timezone.utc),
        "exp": datetime.now(timezone.utc)
        + timedelta(minutes=get_settings().jwt_expire_minutes),
    }
    enc = lambda obj: _b64url(
        json.dumps(obj, default=lambda o: o.isoformat()).encode("utf-8")
    )
    signing_input = f"{enc(header)}.{enc(payload)}"
    return f"{signing_input}.{_sign(signing_input)}"


def verify_token(token: str) -> dict:
    try:
        header_b64, payload_b64, signature = token.split(".")
    except ValueError:
        raise ValueError("token 格式错误")
    signing_input = f"{header_b64}.{payload_b64}"
    if not hmac.compare_digest(signature, _sign(signing_input)):
        raise ValueError("token 签名无效")
    try:
        payload = json.loads(_b64url_decode(payload_b64).decode("utf-8"))
    except (ValueError, UnicodeDecodeError):
        raise ValueError("token 载荷无效")
    exp = payload.get("exp")
    if exp is None:
        raise ValueError("token 缺少过期时间")
    if datetime.fromisoformat(exp) < datetime.now(timezone.utc):
        raise ValueError("token 已过期")
    return payload


def authenticate(username: str, password: str) -> bool:
    settings = get_settings()
    if not settings.admin_password:
        return False
    return username == settings.admin_username and password == settings.admin_password


def require_auth(
    credentials: HTTPAuthorizationCredentials | None = Depends(_bearer),
) -> str:
    settings = get_settings()
    if not settings.admin_password:
        return settings.admin_username
    if credentials is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="未登录",
            headers={"WWW-Authenticate": "Bearer"},
        )
    try:
        payload = verify_token(credentials.credentials)
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="token 无效或已过期",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return payload.get("sub", "")

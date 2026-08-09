from datetime import datetime, timedelta, timezone

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel

from app.config import get_settings
from app.services import auth

router = APIRouter(prefix="/api/auth", tags=["auth"])


class LoginRequest(BaseModel):
    username: str
    password: str


class LoginResponse(BaseModel):
    token: str
    username: str
    expires_at: datetime


@router.post("/login", response_model=LoginResponse)
async def login(req: LoginRequest) -> LoginResponse:
    if not auth.authenticate(req.username, req.password):
        raise HTTPException(status_code=401, detail="用户名或密码错误")
    settings = get_settings()
    expires_at = datetime.now(timezone.utc) + timedelta(
        minutes=settings.jwt_expire_minutes
    )
    return LoginResponse(
        token=auth.create_token(req.username),
        username=req.username,
        expires_at=expires_at,
    )


@router.get("/me")
async def me(username: str = Depends(auth.require_auth)) -> dict:
    return {"username": username}

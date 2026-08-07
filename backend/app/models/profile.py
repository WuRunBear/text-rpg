from __future__ import annotations

from pydantic import BaseModel


class Profile(BaseModel):
    user_id: str = "default"
    name: str = "用户"
    persona: str = ""


class ProfileUpdate(BaseModel):
    name: str | None = None
    persona: str | None = None

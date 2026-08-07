from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, Field

from app.models.chat import ChatMessage
from app.models.game_state import GameState


class Session(BaseModel):
    id: str = Field(default_factory=lambda: "")
    role_id: str
    role_name: str = ""
    system_prompt: str = ""
    messages: list[ChatMessage] = Field(default_factory=list)
    game_state: GameState = Field(default_factory=GameState)
    created_at: datetime = Field(default_factory=datetime.now)
    updated_at: datetime = Field(default_factory=datetime.now)


class SessionSummary(BaseModel):
    id: str
    role_id: str
    role_name: str
    created_at: datetime
    updated_at: datetime


class SessionCreate(BaseModel):
    role_id: str
    role_name: str = ""
    system_prompt: str = ""
    messages: list[ChatMessage] = Field(default_factory=list)


class SessionUpdate(BaseModel):
    role_name: str | None = None
    system_prompt: str | None = None
    messages: list[ChatMessage] | None = None

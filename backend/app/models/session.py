from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, Field

from app.models.chat import ChatMessage
from app.models.game_state import GameState


class Session(BaseModel):
    id: str = Field(default_factory=lambda: "")
    role_id: str = ""
    role_name: str = ""
    system_prompt: str = ""
    character_id: str = ""
    story_id: str = ""
    persona: str = ""
    summary: str = ""
    variables: dict[str, str] = Field(default_factory=dict)
    messages: list[ChatMessage] = Field(default_factory=list)
    game_state: GameState = Field(default_factory=GameState)
    prompt_tokens: int = 0
    completion_tokens: int = 0
    created_at: datetime = Field(default_factory=datetime.now)
    updated_at: datetime = Field(default_factory=datetime.now)


class SessionSummary(BaseModel):
    id: str
    role_id: str
    role_name: str
    character_id: str = ""
    story_id: str = ""
    created_at: datetime
    updated_at: datetime


class SessionCreate(BaseModel):
    character_id: str = ""
    story_id: str = ""
    role_id: str = ""
    role_name: str = ""
    system_prompt: str = ""
    messages: list[ChatMessage] = Field(default_factory=list)


class SessionUpdate(BaseModel):
    role_name: str | None = None
    system_prompt: str | None = None
    messages: list[ChatMessage] | None = None
    persona: str | None = None
    summary: str | None = None
    variables: dict[str, str] | None = None

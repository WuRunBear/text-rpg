from __future__ import annotations

from typing import Any

from pydantic import BaseModel, Field


class Npc(BaseModel):
    id: str
    name: str
    role: str = ""
    description: str = ""
    personality: str = ""
    scenario: str = ""
    first_mes: str = ""
    mes_example: str = ""
    system_prompt: str = ""
    post_history_instructions: str = ""
    creator_notes: str = ""
    alternate_greetings: list[str] = Field(default_factory=list)
    tags: list[str] = Field(default_factory=list)
    avatar_img: str = ""
    extensions: dict[str, Any] = Field(default_factory=dict)


class NpcCreate(BaseModel):
    id: str | None = None
    name: str
    role: str = ""
    description: str = ""
    personality: str = ""
    scenario: str = ""
    first_mes: str = ""
    mes_example: str = ""
    system_prompt: str = ""
    post_history_instructions: str = ""
    creator_notes: str = ""
    alternate_greetings: list[str] = Field(default_factory=list)
    tags: list[str] = Field(default_factory=list)
    avatar_img: str = ""
    extensions: dict[str, Any] = Field(default_factory=dict)

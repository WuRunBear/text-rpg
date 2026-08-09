from __future__ import annotations

from datetime import datetime
from typing import Any, Literal

from pydantic import BaseModel, Field

StoryMode = Literal["novel", "rpg"]
Viewpoint = Literal["protagonist", "director"]


class NpcRole(BaseModel):
    npc_id: str
    role: str = ""
    intro: str = ""


class Story(BaseModel):
    id: str = Field(default_factory=lambda: "")
    title: str
    mode: StoryMode = "novel"
    viewpoint: Viewpoint = "protagonist"
    genre: str = ""
    world_setting: str = ""
    style: str = ""
    opening: str = ""
    protagonist: str = ""
    system_prompt: str = ""
    post_history_instructions: str = ""
    cast: list[NpcRole] = Field(default_factory=list)
    lorebook_entry_ids: list[str] = Field(default_factory=list)
    tags: list[str] = Field(default_factory=list)
    avatar_img: str = ""
    extensions: dict[str, Any] = Field(default_factory=dict)
    created_at: datetime = Field(default_factory=datetime.now)
    updated_at: datetime = Field(default_factory=datetime.now)


class StoryCreate(BaseModel):
    id: str | None = None
    title: str
    mode: StoryMode = "novel"
    viewpoint: Viewpoint = "protagonist"
    genre: str = ""
    world_setting: str = ""
    style: str = ""
    opening: str = ""
    protagonist: str = ""
    system_prompt: str = ""
    post_history_instructions: str = ""
    cast: list[NpcRole] = Field(default_factory=list)
    lorebook_entry_ids: list[str] = Field(default_factory=list)
    tags: list[str] = Field(default_factory=list)
    avatar_img: str = ""
    extensions: dict[str, Any] = Field(default_factory=dict)

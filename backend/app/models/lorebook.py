from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field


class LorebookEntry(BaseModel):
    id: str = ""
    name: str = ""
    keys: list[str] = Field(default_factory=list)
    content: str = ""
    enabled: bool = True
    constant: bool = False
    selective: bool = False
    priority: int = 0
    insertion_order: int = 0
    position: Literal["before_char", "after_char"] = "after_char"
    recursive: bool = False

from __future__ import annotations

from typing import Any

from pydantic import BaseModel, Field


class Goal(BaseModel):
    id: int
    description: str
    status: bool = False


class GameState(BaseModel):
    variables: dict[str, Any] = Field(default_factory=dict)
    goals: list[Goal] = Field(default_factory=list)
    current_location: str = ""
    inventory: list[str] = Field(default_factory=list)

    def get(self, key: str, default: Any = None) -> Any:
        return self.variables.get(key, default)

    def set(self, key: str, value: Any) -> None:
        self.variables[key] = value

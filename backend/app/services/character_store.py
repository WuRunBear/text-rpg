import json
import os
import uuid
from pathlib import Path

from app.config import get_settings
from app.models.character import CharacterCard


def _user_dir() -> Path:
    settings = get_settings()
    d = Path(settings.data_dir) / "characters"
    d.mkdir(parents=True, exist_ok=True)
    return d


def _user_path(character_id: str) -> Path:
    return _user_dir() / f"{character_id}.json"


def get(character_id: str) -> CharacterCard | None:
    path = _user_path(character_id)
    if not path.exists():
        return None
    return CharacterCard.model_validate_json(path.read_text(encoding="utf-8"))


def list_cards() -> list[CharacterCard]:
    cards = []
    for path in sorted(_user_dir().glob("*.json")):
        try:
            cards.append(
                CharacterCard.model_validate_json(path.read_text(encoding="utf-8"))
            )
        except (json.JSONDecodeError, ValueError):
            continue
    return cards


def create(card: CharacterCard) -> CharacterCard:
    if not card.id:
        card.id = f"custom-{uuid.uuid4().hex[:8]}"
    if _user_path(card.id).exists():
        raise ValueError(f"角色卡 {card.id} 已存在")
    _write(card)
    return card


def update(card: CharacterCard) -> CharacterCard:
    if not _user_path(card.id).exists():
        raise ValueError(f"角色卡 {card.id} 不存在")
    _write(card)
    return card


def delete(character_id: str) -> bool:
    path = _user_path(character_id)
    if not path.exists():
        return False
    path.unlink()
    return True


def _write(card: CharacterCard) -> None:
    path = _user_path(card.id)
    tmp = path.with_suffix(".json.tmp")
    tmp.write_text(
        json.dumps(card.model_dump(mode="json"), ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    os.replace(tmp, path)

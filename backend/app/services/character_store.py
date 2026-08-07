import json
import os
import uuid
from pathlib import Path

from app.config import get_settings
from app.models.character import CharacterCard

SEED_IDS = ["zhangxuefeng", "tongjincheng", "elonmusk", "divination", "custom"]


def _seeds_dir() -> Path:
    return Path(__file__).resolve().parent.parent / "seeds" / "characters"


def _user_dir() -> Path:
    settings = get_settings()
    d = Path(settings.data_dir) / "characters"
    d.mkdir(parents=True, exist_ok=True)
    return d


def _user_path(character_id: str) -> Path:
    return _user_dir() / f"{character_id}.json"


def is_builtin(character_id: str) -> bool:
    return (_seeds_dir() / f"{character_id}.json").exists()


def _load_seed(character_id: str) -> CharacterCard | None:
    path = _seeds_dir() / f"{character_id}.json"
    if not path.exists():
        return None
    return CharacterCard.model_validate_json(path.read_text(encoding="utf-8"))


def _load_user(character_id: str) -> CharacterCard | None:
    path = _user_path(character_id)
    if not path.exists():
        return None
    return CharacterCard.model_validate_json(path.read_text(encoding="utf-8"))


def get(character_id: str) -> CharacterCard | None:
    card = _load_user(character_id)
    if card is not None:
        return card
    return _load_seed(character_id)


def list_cards() -> list[CharacterCard]:
    cards = []
    for path in sorted(_seeds_dir().glob("*.json")):
        try:
            cards.append(
                CharacterCard.model_validate_json(path.read_text(encoding="utf-8"))
            )
        except (json.JSONDecodeError, ValueError):
            continue
    for path in sorted(_user_dir().glob("*.json")):
        try:
            card = CharacterCard.model_validate_json(
                path.read_text(encoding="utf-8")
            )
        except (json.JSONDecodeError, ValueError):
            continue
        cards = [c for c in cards if c.id != card.id]
        cards.append(card)
    return cards


def create(card: CharacterCard) -> CharacterCard:
    if not card.id:
        card.id = f"custom-{uuid.uuid4().hex[:8]}"
    if is_builtin(card.id):
        raise ValueError(f"角色卡 {card.id} 是内置角色，不能覆盖")
    if _user_path(card.id).exists():
        raise ValueError(f"角色卡 {card.id} 已存在")
    _write(card)
    return card


def update(card: CharacterCard) -> CharacterCard:
    if is_builtin(card.id):
        raise ValueError(f"角色卡 {card.id} 是内置角色，不能修改")
    if not _user_path(card.id).exists():
        raise ValueError(f"角色卡 {card.id} 不存在")
    _write(card)
    return card


def delete(character_id: str) -> bool:
    if is_builtin(character_id):
        raise ValueError(f"角色卡 {character_id} 是内置角色，不能删除")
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

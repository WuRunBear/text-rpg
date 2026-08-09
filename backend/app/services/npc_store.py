import json
import logging
import os
import shutil
import uuid
from pathlib import Path

from app.config import get_settings
from app.models.npc import Npc

logger = logging.getLogger(__name__)


def _data_dir() -> Path:
    settings = get_settings()
    d = Path(settings.data_dir)
    d.mkdir(parents=True, exist_ok=True)
    return d


def _npc_dir() -> Path:
    d = _data_dir() / "npcs"
    d.mkdir(parents=True, exist_ok=True)
    return d


def _legacy_dir() -> Path:
    return _data_dir() / "characters"


def _npc_path(npc_id: str) -> Path:
    return _npc_dir() / f"{npc_id}.json"


def migrate_legacy() -> int:
    legacy = _legacy_dir()
    if not legacy.exists():
        return 0
    moved = 0
    for path in sorted(legacy.glob("*.json")):
        if not path.is_file():
            continue
        dest = _npc_dir() / path.name
        if dest.exists():
            continue
        shutil.move(str(path), str(dest))
        moved += 1
    if moved:
        logger.info("已从 data/characters 迁移 %d 个 NPC 文件到 data/npcs", moved)
    try:
        if not list(legacy.iterdir()):
            legacy.rmdir()
    except OSError:
        pass
    return moved


def get(npc_id: str) -> Npc | None:
    migrate_legacy()
    path = _npc_path(npc_id)
    if not path.exists():
        return None
    return Npc.model_validate_json(path.read_text(encoding="utf-8"))


def list_npcs() -> list[Npc]:
    migrate_legacy()
    npcs = []
    for path in sorted(_npc_dir().glob("*.json")):
        try:
            npcs.append(Npc.model_validate_json(path.read_text(encoding="utf-8")))
        except (json.JSONDecodeError, ValueError):
            continue
    return npcs


def create(npc: Npc) -> Npc:
    migrate_legacy()
    if not npc.id:
        npc.id = f"custom-{uuid.uuid4().hex[:8]}"
    if _npc_path(npc.id).exists():
        raise ValueError(f"NPC {npc.id} 已存在")
    _write(npc)
    return npc


def update(npc: Npc) -> Npc:
    migrate_legacy()
    if not _npc_path(npc.id).exists():
        raise ValueError(f"NPC {npc.id} 不存在")
    _write(npc)
    return npc


def delete(npc_id: str) -> bool:
    migrate_legacy()
    path = _npc_path(npc_id)
    if not path.exists():
        return False
    path.unlink()
    return True


def _write(npc: Npc) -> None:
    path = _npc_path(npc.id)
    tmp = path.with_suffix(".json.tmp")
    tmp.write_text(
        json.dumps(npc.model_dump(mode="json"), ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    os.replace(tmp, path)

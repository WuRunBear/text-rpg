import json
import os
import re
import uuid
from pathlib import Path

from app.config import get_settings
from app.models.chat import ChatMessage
from app.models.lorebook import LorebookEntry


def _lorebook_dir() -> Path:
    settings = get_settings()
    d = Path(settings.data_dir) / "lorebook"
    d.mkdir(parents=True, exist_ok=True)
    return d


def _path(entry_id: str) -> Path:
    return _lorebook_dir() / f"{entry_id}.json"


def list_entries() -> list[LorebookEntry]:
    entries = []
    for path in _lorebook_dir().glob("*.json"):
        try:
            entry = LorebookEntry.model_validate_json(
                path.read_text(encoding="utf-8")
            )
            entries.append(entry)
        except (json.JSONDecodeError, ValueError):
            continue
    entries.sort(key=lambda e: (e.insertion_order, e.priority, e.id))
    return entries


def get(entry_id: str) -> LorebookEntry | None:
    path = _path(entry_id)
    if not path.exists():
        return None
    return LorebookEntry.model_validate_json(path.read_text(encoding="utf-8"))


def create(entry: LorebookEntry) -> LorebookEntry:
    if not entry.id:
        entry.id = uuid.uuid4().hex[:8]
    if _path(entry.id).exists():
        raise ValueError(f"世界书条目 {entry.id} 已存在")
    _write(entry)
    return entry


def update(entry: LorebookEntry) -> LorebookEntry:
    if not _path(entry.id).exists():
        raise ValueError(f"世界书条目 {entry.id} 不存在")
    _write(entry)
    return entry


def delete(entry_id: str) -> bool:
    path = _path(entry_id)
    if not path.exists():
        return False
    path.unlink()
    return True


def _write(entry: LorebookEntry) -> None:
    path = _path(entry.id)
    tmp = path.with_suffix(".json.tmp")
    tmp.write_text(
        json.dumps(entry.model_dump(mode="json"), ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    os.replace(tmp, path)


def _normalize(text: str) -> str:
    return " ".join(text.split())


def _match_key(key: str, text: str) -> bool:
    k = key.strip()
    if not k:
        return False
    if len(k) > 1 and k.startswith("/") and k.endswith("/"):
        try:
            return re.search(k[1:-1], text) is not None
        except re.error:
            return False
    return _normalize(k) in _normalize(text)


def select_entries(
    user_input: str,
    history: list[ChatMessage],
    entries: list[LorebookEntry],
    scan_depth: int = 4,
) -> list[tuple[str, str]]:
    targets = [user_input]
    targets.extend(
        m.content for m in (history or [])[-scan_depth:]
        if m.role in ("user", "assistant")
    )
    text = _normalize(" ".join(targets))
    user_text = _normalize(user_input)

    selected: list[LorebookEntry] = []
    for e in entries:
        if not e.enabled:
            continue
        if e.constant:
            selected.append(e)
        elif e.selective:
            if any(_match_key(k, user_text) for k in e.keys):
                selected.append(e)
        elif any(_match_key(k, text) for k in e.keys):
            selected.append(e)

    seen = {e.id for e in selected}
    changed = True
    while changed:
        changed = False
        for e in selected:
            if not e.recursive:
                continue
            content_text = _normalize(e.content)
            for other in entries:
                if other.id in seen or not other.enabled:
                    continue
                if any(_match_key(k, content_text) for k in other.keys):
                    selected.append(other)
                    seen.add(other.id)
                    changed = True

    selected.sort(key=lambda e: (e.insertion_order, e.priority))
    return [(e.position, e.content) for e in selected]

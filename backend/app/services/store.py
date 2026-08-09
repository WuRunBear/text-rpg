import json
import os
import uuid
from datetime import datetime
from pathlib import Path

from app.config import get_settings
from app.models.profile import Profile
from app.models.session import Session, SessionSummary

_cached: dict[str, Session] = {}


def _data_dir() -> Path:
    settings = get_settings()
    d = Path(settings.data_dir)
    d.mkdir(parents=True, exist_ok=True)
    return d


def _sessions_dir() -> Path:
    d = _data_dir() / "sessions"
    d.mkdir(parents=True, exist_ok=True)
    return d


def _profile_path() -> Path:
    return _data_dir() / "profile.json"


def get_profile() -> Profile:
    path = _profile_path()
    if path.exists():
        try:
            return Profile.model_validate_json(path.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, ValueError):
            pass
    return Profile()


def update_profile(profile: Profile) -> Profile:
    path = _profile_path()
    tmp = path.with_suffix(".json.tmp")
    tmp.write_text(
        json.dumps(profile.model_dump(mode="json"), ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    os.replace(tmp, path)
    return profile


def _path(session_id: str) -> Path:
    return _sessions_dir() / f"{session_id}.json"


def create(session: Session) -> Session:
    session_id = session.id or uuid.uuid4().hex
    session.id = session_id
    now = datetime.now()
    session.created_at = now
    session.updated_at = now
    _cached[session_id] = session
    _write(session)
    return session


def get(session_id: str) -> Session | None:
    if session_id in _cached:
        return _cached[session_id]
    path = _path(session_id)
    if not path.exists():
        return None
    session = Session.model_validate_json(path.read_text(encoding="utf-8"))
    _cached[session_id] = session
    return session


def list_sessions() -> list[SessionSummary]:
    sessions = []
    for path in _sessions_dir().glob("*.json"):
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
            sessions.append(
                SessionSummary(
                    id=data["id"],
                    role_id=data.get("role_id", ""),
                    role_name=data.get("role_name", ""),
                    character_id=data.get("character_id", ""),
                    story_id=data.get("story_id", ""),
                    created_at=data.get("created_at"),
                    updated_at=data.get("updated_at"),
                )
            )
        except (json.JSONDecodeError, KeyError):
            continue
    sessions.sort(key=lambda s: s.updated_at, reverse=True)
    return sessions


def delete(session_id: str) -> bool:
    _cached.pop(session_id, None)
    path = _path(session_id)
    if not path.exists():
        return False
    path.unlink()
    return True


def update(session: Session) -> Session:
    session.updated_at = datetime.now()
    _cached[session.id] = session
    _write(session)
    return session


def _write(session: Session) -> None:
    path = _path(session.id)
    tmp = path.with_suffix(".json.tmp")
    tmp.write_text(
        json.dumps(session.model_dump(mode="json"), ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    os.replace(tmp, path)

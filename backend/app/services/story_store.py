import json
import os
import uuid
from datetime import datetime
from pathlib import Path

from app.config import get_settings
from app.models.story import Story


def _stories_dir() -> Path:
    settings = get_settings()
    d = Path(settings.data_dir) / "stories"
    d.mkdir(parents=True, exist_ok=True)
    return d


def _path(story_id: str) -> Path:
    return _stories_dir() / f"{story_id}.json"


def get(story_id: str) -> Story | None:
    path = _path(story_id)
    if not path.exists():
        return None
    return Story.model_validate_json(path.read_text(encoding="utf-8"))


def list_stories() -> list[Story]:
    stories = []
    for path in sorted(_stories_dir().glob("*.json")):
        try:
            stories.append(Story.model_validate_json(path.read_text(encoding="utf-8")))
        except (json.JSONDecodeError, ValueError):
            continue
    stories.sort(key=lambda s: s.updated_at, reverse=True)
    return stories


def create(story: Story) -> Story:
    if not story.id:
        story.id = f"story-{uuid.uuid4().hex[:8]}"
    if _path(story.id).exists():
        raise ValueError(f"故事 {story.id} 已存在")
    now = datetime.now()
    story.created_at = now
    story.updated_at = now
    _write(story)
    return story


def update(story: Story) -> Story:
    if not _path(story.id).exists():
        raise ValueError(f"故事 {story.id} 不存在")
    story.updated_at = datetime.now()
    _write(story)
    return story


def delete(story_id: str) -> bool:
    path = _path(story_id)
    if not path.exists():
        return False
    path.unlink()
    return True


def _write(story: Story) -> None:
    path = _path(story.id)
    tmp = path.with_suffix(".json.tmp")
    tmp.write_text(
        json.dumps(story.model_dump(mode="json"), ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    os.replace(tmp, path)

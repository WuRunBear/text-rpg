import pytest
from pydantic_settings import SettingsConfigDict

from app.config import Settings
from app.models.story import NpcRole, Story
from app.services import story_store


@pytest.fixture
def tmp_settings(tmp_path, monkeypatch):
    class TmpSettings(Settings):
        model_config = SettingsConfigDict(env_file=None, extra="ignore")

        data_dir: str = str(tmp_path)

    monkeypatch.setattr(story_store, "get_settings", lambda: TmpSettings())
    return TmpSettings()


def _make_story(title="雾都迷案"):
    return Story(
        id="",
        title=title,
        mode="rpg",
        viewpoint="protagonist",
        genre="悬疑",
        world_setting="紫色大雾笼罩的城市",
        opening="你站在雾都车站门口……",
        cast=[NpcRole(npc_id="n1", role="门卫", intro="守夜人")],
        lorebook_entry_ids=["l1", "l2"],
        tags=["悬疑"],
    )


def test_create_get_update_delete(tmp_settings):
    story = story_store.create(_make_story())
    assert story.id.startswith("story-")
    loaded = story_store.get(story.id)
    assert loaded is not None
    assert loaded.title == "雾都迷案"
    assert loaded.mode == "rpg"
    assert loaded.cast[0].npc_id == "n1"

    story.title = "改名"
    story_store.update(story)
    assert story_store.get(story.id).title == "改名"
    assert story_store.get(story.id).created_at <= story_store.get(story.id).updated_at

    assert story_store.delete(story.id) is True
    assert story_store.get(story.id) is None
    assert story_store.delete(story.id) is False


def test_list_sorted_by_updated_at(tmp_settings):
    first = story_store.create(_make_story("A"))
    story_store.create(_make_story("B"))
    stories = story_store.list_stories()
    assert [s.title for s in stories] == ["B", "A"]

    first.title = "A2"
    story_store.update(first)
    stories = story_store.list_stories()
    assert stories[0].title == "A2"


def test_empty_list(tmp_settings):
    assert story_store.list_stories() == []


def test_duplicate_create_rejected(tmp_settings):
    story = _make_story()
    story.id = "story-dup"
    story_store.create(story)
    with pytest.raises(ValueError):
        story_store.create(story)


def test_update_missing_rejected(tmp_settings):
    story = _make_story()
    story.id = "story-missing"
    with pytest.raises(ValueError):
        story_store.update(story)

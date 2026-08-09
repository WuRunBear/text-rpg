import json

import pytest
from pydantic_settings import SettingsConfigDict

from app.config import Settings
from app.models.npc import Npc
from app.services import npc_store


@pytest.fixture
def tmp_settings(tmp_path, monkeypatch):
    class TmpSettings(Settings):
        model_config = SettingsConfigDict(env_file=None, extra="ignore")

        data_dir: str = str(tmp_path)

    monkeypatch.setattr(npc_store, "get_settings", lambda: TmpSettings())
    return TmpSettings()


def _make_npc(name="诸葛亮"):
    return Npc(
        id="",
        name=name,
        role="军师",
        description="卧龙先生",
        personality="足智多谋",
    )


def test_create_get_update_delete_npc(tmp_settings):
    npc = npc_store.create(_make_npc())
    assert npc.id.startswith("custom-")
    loaded = npc_store.get(npc.id)
    assert loaded is not None
    assert loaded.name == "诸葛亮"
    assert loaded.role == "军师"

    npc.personality = "神机妙算"
    npc_store.update(npc)
    assert npc_store.get(npc.id).personality == "神机妙算"

    assert npc_store.delete(npc.id) is True
    assert npc_store.get(npc.id) is None
    assert npc_store.delete(npc.id) is False


def test_npc_visible_in_list(tmp_settings):
    npc_store.create(_make_npc())
    ids = [c.id for c in npc_store.list_npcs()]
    assert any(i.startswith("custom-") for i in ids)


def test_empty_list_when_no_npcs(tmp_settings):
    assert npc_store.list_npcs() == []


def test_duplicate_create_rejected(tmp_settings):
    npc = _make_npc()
    npc.id = "custom-dup"
    npc_store.create(npc)
    with pytest.raises(ValueError):
        npc_store.create(npc)


def test_update_missing_npc_rejected(tmp_settings):
    npc = _make_npc()
    npc.id = "custom-missing"
    with pytest.raises(ValueError):
        npc_store.update(npc)


def test_migrate_legacy_moves_characters_to_npcs(tmp_settings):
    legacy = npc_store._data_dir() / "characters"
    legacy.mkdir(parents=True)
    old_file = {
        "id": "custom-old",
        "name": "老角色",
        "description": "旧角色卡",
    }
    (legacy / "custom-old.json").write_text(
        json.dumps(old_file, ensure_ascii=False), encoding="utf-8"
    )

    assert npc_store.migrate_legacy() == 1
    loaded = npc_store.get("custom-old")
    assert loaded is not None
    assert loaded.name == "老角色"
    assert not legacy.exists()


def test_migrate_legacy_idempotent(tmp_settings):
    legacy = npc_store._data_dir() / "characters"
    legacy.mkdir(parents=True)
    (legacy / "custom-a.json").write_text(
        json.dumps({"id": "custom-a", "name": "A"}, ensure_ascii=False),
        encoding="utf-8",
    )
    assert npc_store.migrate_legacy() == 1
    assert npc_store.migrate_legacy() == 0


def test_migrate_skips_existing_target(tmp_settings):
    npc_store.create(_make_npc("保留"))
    legacy = npc_store._data_dir() / "characters"
    legacy.mkdir(parents=True)
    # 同名文件已在 npcs 目录，不应覆盖
    moved = npc_store.migrate_legacy()
    assert moved == 0

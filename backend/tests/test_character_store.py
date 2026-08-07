import pytest
from pydantic_settings import SettingsConfigDict

from app.config import Settings
from app.models.character import CharacterCard
from app.services import character_store


@pytest.fixture
def tmp_settings(tmp_path, monkeypatch):
    class TmpSettings(Settings):
        model_config = SettingsConfigDict(env_file=None, extra="ignore")

        data_dir: str = str(tmp_path)

    monkeypatch.setattr(character_store, "get_settings", lambda: TmpSettings())
    return TmpSettings()


def _make_card(name="诸葛亮"):
    return CharacterCard(
        id="",
        name=name,
        description="卧龙先生",
        personality="足智多谋",
    )


def test_seed_cards_loadable(tmp_settings):
    cards = character_store.list_cards()
    ids = [c.id for c in cards]
    assert "zhangxuefeng" in ids
    assert "divination" in ids
    card = character_store.get("zhangxuefeng")
    assert card is not None
    assert card.first_mes
    assert card.creator_notes
    assert character_store.is_builtin("zhangxuefeng")


def test_create_get_update_delete_user_card(tmp_settings):
    card = character_store.create(_make_card())
    assert card.id.startswith("custom-")
    loaded = character_store.get(card.id)
    assert loaded is not None
    assert loaded.name == "诸葛亮"

    card.personality = "神机妙算"
    character_store.update(card)
    assert character_store.get(card.id).personality == "神机妙算"

    assert character_store.delete(card.id) is True
    assert character_store.get(card.id) is None
    assert character_store.delete(card.id) is False


def test_builtin_card_protected(tmp_settings):
    with pytest.raises(ValueError):
        character_store.create(CharacterCard(id="zhangxuefeng", name="张雪峰"))
    with pytest.raises(ValueError):
        character_store.delete("zhangxuefeng")


def test_user_card_visible_in_list(tmp_settings):
    character_store.create(_make_card())
    ids = [c.id for c in character_store.list_cards()]
    assert any(i.startswith("custom-") for i in ids)

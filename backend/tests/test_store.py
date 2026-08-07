import pytest
from pydantic_settings import SettingsConfigDict

from app.config import Settings
from app.models.chat import ChatMessage
from app.models.game_state import GameState
from app.models.session import Session
from app.services import store


@pytest.fixture
def tmp_settings(tmp_path, monkeypatch):
    class TmpSettings(Settings):
        model_config = SettingsConfigDict(
            env_file=None, extra="ignore"
        )

        data_dir: str = str(tmp_path)

    monkeypatch.setattr(store, "get_settings", lambda: TmpSettings())
    return TmpSettings()


def _make_session(role_id="zhangxuefeng", role_name="张雪峰"):
    return Session(
        role_id=role_id,
        role_name=role_name,
        system_prompt="你是张雪峰",
        messages=[ChatMessage(role="user", content="你好")],
    )


def test_create_and_get(tmp_settings):
    session = store.create(_make_session())
    assert session.id
    loaded = store.get(session.id)
    assert loaded is not None
    assert loaded.role_id == "zhangxuefeng"
    assert loaded.messages[0].content == "你好"
    assert loaded.created_at == session.created_at


def test_get_missing(tmp_settings):
    assert store.get("nope") is None


def test_list_sorted_by_updated_at(tmp_settings):
    s1 = store.create(_make_session(role_id="a"))
    s2 = store.create(_make_session(role_id="b"))
    s2.game_state = GameState(current_location="北京")
    store.update(s2)
    sessions = store.list_sessions()
    assert [s.id for s in sessions] == [s2.id, s1.id]
    assert sessions[0].role_name == "张雪峰"


def test_update_persists_game_state(tmp_settings):
    session = store.create(_make_session())
    session.game_state = GameState(current_location="北京")
    session.messages.append(ChatMessage(role="assistant", content="回复"))
    store.update(session)
    loaded = store.get(session.id)
    assert loaded.game_state.current_location == "北京"
    assert len(loaded.messages) == 2
    assert loaded.updated_at >= loaded.created_at


def test_delete(tmp_settings):
    session = store.create(_make_session())
    assert store.delete(session.id) is True
    assert store.get(session.id) is None
    assert store.delete(session.id) is False


def test_atomic_write_no_tmp_leftover(tmp_settings):
    store.create(_make_session())
    files = list((store._sessions_dir()).glob("*"))
    assert all(f.suffix == ".json" for f in files)

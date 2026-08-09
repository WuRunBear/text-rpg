import asyncio

import pytest

from app.models.game_state import GameState
from app.models.session import Session
from app.services import state_updater

STATE_JSON = """```json
{
  "variables": {"生命": 70, "金币": 10},
  "goals": [{"id": 1, "description": "找到月影会", "status": false}],
  "current_location": "车站广场",
  "inventory": ["手电筒"]
}
```"""


def test_strip_fences():
    assert state_updater._strip_fences("```json\n{\"a\": 1}\n```") == '{"a": 1}'
    assert state_updater._strip_fences('{"a": 1}') == '{"a": 1}'


def test_parse_state_with_fences():
    state = state_updater.parse_state(STATE_JSON, GameState())
    assert state.variables == {"生命": 70, "金币": 10}
    assert state.current_location == "车站广场"
    assert state.inventory == ["手电筒"]
    assert len(state.goals) == 1
    assert state.goals[0].description == "找到月影会"
    assert state.goals[0].status is False


def test_parse_state_plain_json():
    state = state_updater.parse_state(
        '{"variables": {}, "goals": [], "current_location": "巷口", "inventory": []}',
        GameState(),
    )
    assert state.current_location == "巷口"
    assert state.variables == {}
    assert state.goals == []


def test_parse_state_invalid_raises():
    with pytest.raises(ValueError):
        state_updater.parse_state("not json", GameState())


def test_parse_state_missing_fields_defaults():
    state = state_updater.parse_state('{"variables": {}}', GameState())
    assert state.current_location == ""
    assert state.inventory == []
    assert state.goals == []


def _fake_llm(content):
    async def fake(messages, **kw):
        return content

    return fake


def test_update_success_writes_state():
    session = Session(id="s", game_state=GameState())
    new_state = asyncio.run(
        state_updater.update_game_state(
            session, "剧情段落……", _fake_llm(STATE_JSON), model="cheap-model"
        )
    )
    assert new_state.current_location == "车站广场"
    assert session.game_state.current_location == "车站广场"


def test_update_failure_keeps_old_state():
    old = GameState(current_location="旧地点")
    session = Session(id="s", game_state=old)
    new_state = asyncio.run(
        state_updater.update_game_state(
            session, "剧情段落……", _fake_llm("not json at all")
        )
    )
    assert new_state.current_location == "旧地点"
    assert session.game_state.current_location == "旧地点"

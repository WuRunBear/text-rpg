import asyncio

import pytest

from app.models.lorebook import LorebookEntry
from app.services import importer

PROMPT = "你是张雪峰，考研名师。\n\n## 世界观\n故事发生在神州大陆，修仙者与凡人共存。\n\n## 说话风格\n用东北大哥语气。"

WORLD_JSON = """```json
{
  "lorebook": [
    {
      "name": "神州大陆",
      "keys": ["神州大陆", "修仙者"],
      "content": "故事发生在神州大陆，修仙者与凡人共存。",
      "constant": false,
      "selective": false,
      "position": "after_char"
    }
  ],
  "character_names": ["张雪峰", "马老师"]
}
```"""

CHAR_JSON = """```json
{
  "name": "张雪峰",
  "role": "考研名师",
  "description": "考研名师",
  "personality": "东北大哥语气，快节奏段子化",
  "scenario": "普通家庭孩子来咨询志愿填报",
  "first_mes": "你好，我是张雪峰。",
  "mes_example": "",
  "system_prompt": "不跳出角色",
  "post_history_instructions": "不要跳出角色",
  "tags": ["导师", "志愿填报"]
}
```"""

CHAR2_JSON = CHAR_JSON.replace("张雪峰", "马老师").replace("考研名师", "职场导师")

REFINE_JSON = """{"lorebook": [{"name": "师徒关系", "keys": ["师徒"], "content": "张雪峰是马老师的师父。"}]}"""


def test_strip_fences():
    assert importer._strip_fences("```json\n{\"a\": 1}\n```") == '{"a": 1}'
    assert importer._strip_fences('{"a": 1}') == '{"a": 1}'


def test_parse_world_response():
    entries, names = importer.parse_world_response(WORLD_JSON, 8, 6)
    assert len(entries) == 1
    assert entries[0].name == "神州大陆"
    assert entries[0].keys == ["神州大陆", "修仙者"]
    assert entries[0].position == "after_char"
    assert entries[0].id == ""
    assert names == ["张雪峰", "马老师"]


def test_parse_world_response_limits():
    entries, names = importer.parse_world_response(WORLD_JSON, 0, 1)
    assert entries == []
    assert names == ["张雪峰"]


def test_parse_world_response_missing_characters():
    entries, names = importer.parse_world_response('{"lorebook": []}', 8, 6)
    assert entries == []
    assert names == []


def test_parse_world_response_invalid_json():
    with pytest.raises(ValueError):
        importer.parse_world_response("not json at all", 8, 6)


def test_parse_character_response():
    card = importer.parse_character_response(CHAR_JSON, "hint", PROMPT)
    assert card.id == ""
    assert card.name == "张雪峰"
    assert card.role == "考研名师"
    assert card.personality.startswith("东北大哥语气")
    assert card.first_mes
    assert card.tags == ["导师", "志愿填报"]
    assert PROMPT in card.creator_notes


def test_parse_character_response_empty_name_falls_back():
    text = '{"name": "  ", "personality": "孤傲"}'
    card = importer.parse_character_response(text, "诸葛亮", PROMPT)
    assert card.name == "诸葛亮"


def test_parse_refine_response():
    entries = importer.parse_refine_response(REFINE_JSON, 8)
    assert len(entries) == 1
    assert entries[0].name == "师徒关系"
    assert entries[0].keys == ["师徒"]


def test_merge_lorebook_dedup_and_cap():
    e1 = LorebookEntry(id="", name="神州大陆", content="A")
    e2 = LorebookEntry(id="", name="师徒关系", content="B")
    dup = LorebookEntry(id="", name="神州大陆", content="重复")
    merged = importer.merge_lorebook([e1, e2], [dup], 2)
    assert [e.name for e in merged] == ["神州大陆", "师徒关系"]
    assert merged[0].content == "A"


def test_merge_lorebook_limit():
    e1 = LorebookEntry(id="", name="A", content="A")
    e2 = LorebookEntry(id="", name="B", content="B")
    e3 = LorebookEntry(id="", name="C", content="C")
    merged = importer.merge_lorebook([e1], [e2, e3], 2)
    assert [e.name for e in merged] == ["A", "B"]


def _queue_fake(queue):
    calls = []

    async def fake_llm(messages, **kw):
        calls.append(messages)
        return queue.pop(0)

    return fake_llm, calls


def test_extract_full_flow(monkeypatch):
    queue = [WORLD_JSON, CHAR_JSON, CHAR2_JSON, REFINE_JSON]
    fake_llm, calls = _queue_fake(queue)
    monkeypatch.setattr(importer.llm, "chat_messages", fake_llm)

    characters, entries = asyncio.run(importer.extract(PROMPT, "name_hint"))
    assert len(calls) == 4
    assert len(characters) == 2
    assert characters[0].name == "张雪峰"
    assert characters[1].name == "马老师"
    assert "提取角色「张雪峰」" in calls[1][1]["content"]
    assert "提取角色「马老师」" in calls[2][1]["content"]
    assert len(entries) == 2
    assert [e.name for e in entries] == ["神州大陆", "师徒关系"]
    assert calls[0][0]["content"] == importer.WORLD_PROMPT
    assert calls[3][0]["content"] == importer.REFINE_PROMPT


def test_extract_world_retry_then_success(monkeypatch):
    queue = ["bad json", WORLD_JSON, CHAR_JSON, CHAR2_JSON, REFINE_JSON]
    fake_llm, calls = _queue_fake(queue)
    monkeypatch.setattr(importer.llm, "chat_messages", fake_llm)

    characters, entries = asyncio.run(importer.extract(PROMPT, ""))
    assert len(calls) == 5
    assert calls[0][0]["content"] == importer.WORLD_PROMPT
    assert len(characters) == 2
    assert len(entries) == 2


def test_extract_character_failure_skips(monkeypatch):
    queue = [WORLD_JSON, "bad json", "bad json", CHAR2_JSON, REFINE_JSON]
    fake_llm, calls = _queue_fake(queue)
    monkeypatch.setattr(importer.llm, "chat_messages", fake_llm)

    characters, entries = asyncio.run(importer.extract(PROMPT, ""))
    assert len(characters) == 1
    assert characters[0].name == "马老师"
    assert len(entries) == 2


def test_extract_all_characters_fail_raises(monkeypatch):
    queue = [WORLD_JSON, "bad json", "bad json", "bad json", "bad json"]
    fake_llm, calls = _queue_fake(queue)
    monkeypatch.setattr(importer.llm, "chat_messages", fake_llm)

    with pytest.raises(ValueError, match="未能提取任何 NPC"):
        asyncio.run(importer.extract(PROMPT, ""))


def test_extract_empty_names_fallback(monkeypatch):
    empty_world = '{"lorebook": [], "character_names": []}'
    no_name_char = '{"personality": "孤傲"}'
    queue = [empty_world, empty_world, no_name_char, REFINE_JSON]
    fake_llm, calls = _queue_fake(queue)
    monkeypatch.setattr(importer.llm, "chat_messages", fake_llm)

    characters, entries = asyncio.run(importer.extract(PROMPT, "诸葛亮"))
    assert len(calls) == 4
    assert "至少一个角色名称" in calls[1][1]["content"]
    assert len(characters) == 1
    assert characters[0].name == "诸葛亮"
    assert len(entries) == 1
    assert entries[0].name == "师徒关系"


def test_extract_refine_failure_not_fatal(monkeypatch):
    queue = [WORLD_JSON, CHAR_JSON, CHAR2_JSON, "bad json", "bad json"]
    fake_llm, calls = _queue_fake(queue)
    monkeypatch.setattr(importer.llm, "chat_messages", fake_llm)

    characters, entries = asyncio.run(importer.extract(PROMPT, ""))
    assert len(characters) == 2
    assert len(entries) == 1
    assert entries[0].name == "神州大陆"


def test_extract_exclude_names_skips_existing(monkeypatch):
    queue = [WORLD_JSON, CHAR2_JSON, REFINE_JSON]
    fake_llm, calls = _queue_fake(queue)
    monkeypatch.setattr(importer.llm, "chat_messages", fake_llm)

    characters, entries = asyncio.run(importer.extract(PROMPT, "", ["张雪峰"]))
    assert len(calls) == 3
    assert "已提取角色：张雪峰" in calls[0][1]["content"]
    assert "列出尚未提取的其他角色" in calls[0][1]["content"]
    assert len(characters) == 1
    assert characters[0].name == "马老师"
    assert "提取角色「马老师」" in calls[1][1]["content"]


def test_extract_stream_events_order(monkeypatch):
    queue = [WORLD_JSON, CHAR_JSON, CHAR2_JSON, REFINE_JSON]
    fake_llm, calls = _queue_fake(queue)
    monkeypatch.setattr(importer.llm, "chat_messages", fake_llm)

    events = []

    async def run():
        async for event, item in importer.extract_stream(PROMPT, ""):
            events.append((event, item.name if hasattr(item, "name") else item))

    asyncio.run(run())
    assert [e for e, _ in events] == ["lorebook", "character", "character", "lorebook"]
    assert events[0][1] == "神州大陆"
    assert events[1][1] == "张雪峰"
    assert events[2][1] == "马老师"
    assert events[3][1] == "师徒关系"


def test_extract_stream_raises_on_empty_prompt():
    with pytest.raises(ValueError):
        asyncio.run(importer.extract_stream("  ").__anext__())


def test_extract_empty_prompt_rejected():
    with pytest.raises(ValueError):
        asyncio.run(importer.extract("  "))

import asyncio
import json

import pytest

from app.models.lorebook import LorebookEntry
from app.services import importer, llm

PROMPT = "你是张雪峰，考研名师。\n\n## 世界观\n故事发生在神州大陆，修仙者与凡人共存。\n\n## 说话风格\n用东北大哥语气。"

WORLD_JSON = """```json
{
  "story": {
    "title": "雾都修仙传",
    "mode": "rpg",
    "viewpoint": "protagonist",
    "genre": "玄幻",
    "style": "冷峻",
    "world_setting": "神州大陆，修仙者与凡人共存，紫色大雾笼罩都城。",
    "opening": "你站在雾都城门下，雾气中传来钟声。",
    "protagonist": "张雪峰"
  },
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
    story, entries, names = importer.parse_world_response(WORLD_JSON, 8, 6)
    assert story.title == "雾都修仙传"
    assert story.mode == "rpg"
    assert story.viewpoint == "protagonist"
    assert story.genre == "玄幻"
    assert story.opening
    assert story.protagonist == "张雪峰"
    assert len(entries) == 1
    assert entries[0].name == "神州大陆"
    assert entries[0].keys == ["神州大陆", "修仙者"]
    assert entries[0].position == "after_char"
    assert entries[0].id == ""
    assert names == ["张雪峰", "马老师"]


def test_parse_world_response_limits():
    story, entries, names = importer.parse_world_response(WORLD_JSON, 0, 1)
    assert entries == []
    assert names == ["张雪峰"]
    assert story.title == "雾都修仙传"


def test_parse_world_response_missing_characters():
    story, entries, names = importer.parse_world_response('{"lorebook": []}', 8, 6)
    assert entries == []
    assert names == []
    assert story.title == "未命名故事"


def test_parse_world_response_invalid_json():
    with pytest.raises(ValueError):
        importer.parse_world_response("not json at all", 8, 6)


def test_parse_story_invalid_mode_and_viewpoint_fallback():
    text = (
        '{"story": {"title": "X", "mode": "bad", "viewpoint": "bad", "world_setting": "W"},'
        ' "lorebook": [], "character_names": []}'
    )
    story, entries, names = importer.parse_world_response(text, 8, 6)
    assert story.mode == "rpg"
    assert story.viewpoint == "protagonist"
    assert story.world_setting == "W"


def test_parse_story_world_setting_fallback_from_entries():
    text = (
        '{"story": {"title": "Y"}, "lorebook": [{"name": "A", "keys": ["a"], "content": "设定A"},'
        ' {"name": "B", "keys": ["b"], "content": "设定B"}], "character_names": []}'
    )
    story, entries, names = importer.parse_world_response(text, 8, 6)
    assert story.world_setting == "设定A；设定B"


def test_parse_story_without_story_object():
    story, entries, names = importer.parse_world_response('{"lorebook": []}', 8, 6)
    assert story.title == "未命名故事"
    assert story.mode == "rpg"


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

    story, characters, entries = asyncio.run(importer.extract(PROMPT, "name_hint"))
    assert len(calls) == 4
    assert story.title == "雾都修仙传"
    assert story.mode == "rpg"
    assert len(characters) == 2
    assert characters[0].name == "张雪峰"
    assert characters[1].name == "马老师"
    assert "提取角色「张雪峰」" in calls[1][1]["content"]
    assert "提取角色「马老师」" in calls[2][1]["content"]
    assert len(entries) == 2
    assert [e.name for e in entries] == ["神州大陆", "师徒关系"]
    assert calls[0][0]["content"] == importer.WORLD_PROMPT
    assert calls[3][0]["content"] == importer.REFINE_PROMPT
    assert [c.npc_id for c in story.cast] == ["张雪峰", "马老师"]
    assert [c.role for c in story.cast] == ["考研名师", "职场导师"]
    assert story.lorebook_entry_ids == ["神州大陆", "师徒关系"]


def test_extract_world_retry_then_success(monkeypatch):
    queue = ["bad json", WORLD_JSON, CHAR_JSON, CHAR2_JSON, REFINE_JSON]
    fake_llm, calls = _queue_fake(queue)
    monkeypatch.setattr(importer.llm, "chat_messages", fake_llm)

    story, characters, entries = asyncio.run(importer.extract(PROMPT, ""))
    assert len(calls) == 5
    assert calls[0][0]["content"] == importer.WORLD_PROMPT
    assert len(characters) == 2
    assert len(entries) == 2
    assert story.title == "雾都修仙传"


def test_extract_character_failure_skips(monkeypatch):
    queue = [WORLD_JSON, "bad json", "bad json", CHAR2_JSON, REFINE_JSON]
    fake_llm, calls = _queue_fake(queue)
    monkeypatch.setattr(importer.llm, "chat_messages", fake_llm)

    story, characters, entries = asyncio.run(importer.extract(PROMPT, ""))
    assert len(characters) == 1
    assert characters[0].name == "马老师"
    assert len(entries) == 2
    assert [c.npc_id for c in story.cast] == ["马老师"]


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

    story, characters, entries = asyncio.run(importer.extract(PROMPT, "诸葛亮"))
    assert len(calls) == 4
    assert "至少一个角色名称" in calls[1][1]["content"]
    assert len(characters) == 1
    assert characters[0].name == "诸葛亮"
    assert len(entries) == 1
    assert entries[0].name == "师徒关系"
    assert story.title == "未命名故事"
    assert [c.npc_id for c in story.cast] == ["诸葛亮"]


def test_extract_refine_failure_not_fatal(monkeypatch):
    queue = [WORLD_JSON, CHAR_JSON, CHAR2_JSON, "bad json", "bad json"]
    fake_llm, calls = _queue_fake(queue)
    monkeypatch.setattr(importer.llm, "chat_messages", fake_llm)

    story, characters, entries = asyncio.run(importer.extract(PROMPT, ""))
    assert len(characters) == 2
    assert len(entries) == 1
    assert entries[0].name == "神州大陆"
    assert story.lorebook_entry_ids == ["神州大陆"]


def test_extract_exclude_names_skips_existing(monkeypatch):
    queue = [WORLD_JSON, CHAR2_JSON, REFINE_JSON]
    fake_llm, calls = _queue_fake(queue)
    monkeypatch.setattr(importer.llm, "chat_messages", fake_llm)

    story, characters, entries = asyncio.run(importer.extract(PROMPT, "", ["张雪峰"]))
    assert len(calls) == 3
    assert "已提取角色：张雪峰" in calls[0][1]["content"]
    assert "列出尚未提取的其他角色" in calls[0][1]["content"]
    assert len(characters) == 1
    assert characters[0].name == "马老师"
    assert "提取角色「马老师」" in calls[1][1]["content"]
    assert [c.npc_id for c in story.cast] == ["马老师"]


def test_extract_stream_events_order(monkeypatch):
    queue = [WORLD_JSON, CHAR_JSON, CHAR2_JSON, REFINE_JSON]
    fake_llm, calls = _queue_fake(queue)
    monkeypatch.setattr(importer.llm, "chat_messages", fake_llm)

    events = []

    async def run():
        async for event, item in importer.extract_stream(PROMPT, ""):
            events.append((event, item.name if hasattr(item, "name") else item))

    asyncio.run(run())
    assert [e for e, _ in events] == ["story", "lorebook", "character", "character", "lorebook"]
    assert events[0][1].title == "雾都修仙传"
    assert events[1][1] == "神州大陆"
    assert events[2][1] == "张雪峰"
    assert events[3][1] == "马老师"
    assert events[4][1] == "师徒关系"


def test_extract_stream_raises_on_empty_prompt():
    with pytest.raises(ValueError):
        asyncio.run(importer.extract_stream("  ").__anext__())


def test_extract_empty_prompt_rejected():
    with pytest.raises(ValueError):
        asyncio.run(importer.extract("  "))


def test_llm_call_json_default_retries(monkeypatch):
    calls = []

    async def fake_llm(messages, **kw):
        calls.append(messages)
        return "not json"

    monkeypatch.setattr(importer.llm, "chat_messages", fake_llm)
    with pytest.raises(ValueError, match="重试 2 次"):
        asyncio.run(
            importer._llm_call_json([{"role": "user", "content": "x"}], lambda t: json.loads(t))
        )
    assert len(calls) == importer.LLM_RETRIES


def test_llm_call_json_custom_retries(monkeypatch):
    calls = []

    async def fake_llm(messages, **kw):
        calls.append(messages)
        return "not json"

    monkeypatch.setattr(importer.llm, "chat_messages", fake_llm)
    with pytest.raises(ValueError, match="重试 5 次"):
        asyncio.run(
            importer._llm_call_json(
                [{"role": "user", "content": "x"}], lambda t: json.loads(t), retries=5
            )
        )
    assert len(calls) == 5


def test_llm_call_json_retries_llm_error(monkeypatch):
    calls = []

    async def fake_llm(messages, **kw):
        calls.append(messages)
        raise llm.LLMError("模型未返回内容")

    monkeypatch.setattr(importer.llm, "chat_messages", fake_llm)
    with pytest.raises(ValueError, match="AI 解析失败（重试 3 次）：模型未返回内容"):
        asyncio.run(
            importer._llm_call_json(
                [{"role": "user", "content": "x"}], lambda t: json.loads(t), retries=3
            )
        )
    assert len(calls) == 3


def test_extract_character_llm_error_retried_then_skipped(monkeypatch):
    calls = []

    async def fake_llm(messages, **kw):
        calls.append(messages)
        content = messages[1]["content"]
        if content.startswith("角色名称提示") and "请提取角色" not in content:
            return WORLD_JSON
        raise llm.LLMError("模型未返回内容")

    monkeypatch.setattr(importer.llm, "chat_messages", fake_llm)
    with pytest.raises(ValueError, match="未能提取任何 NPC"):
        asyncio.run(importer.extract(PROMPT, "", retries=2))
    # 世界阶段 1 次 + 2 个角色各重试 2 次
    assert len(calls) == 1 + 2 * 2


def test_progress_events_full_flow(monkeypatch):
    queue = [WORLD_JSON, CHAR_JSON, CHAR2_JSON, REFINE_JSON]
    fake_llm, calls = _queue_fake(queue)
    monkeypatch.setattr(importer.llm, "chat_messages", fake_llm)

    events = []
    story, characters, entries = asyncio.run(
        importer.extract(PROMPT, "", progress=events.append)
    )
    kinds = [e["event"] for e in events]
    assert kinds == [
        "stage", "attempt", "result",  # world
        "stage", "attempt", "result",  # 张雪峰
        "stage", "attempt", "result",  # 马老师
        "stage", "attempt", "result",  # refine
    ]
    assert events[0] == {"event": "stage", "stage": "world",
                         "message": "正在分析世界观、故事框架与角色名单…"}
    assert events[1]["event"] == "attempt"
    assert events[1]["attempt"] == 1
    assert events[1]["retries"] == importer.LLM_RETRIES
    assert events[1]["stage"] == "world"
    assert events[2]["ok"] is True
    assert events[2]["attempts"] == 1
    assert events[2]["names"] == 2
    assert events[3]["stage"] == "character"
    assert events[3]["name"] == "张雪峰"
    assert events[4]["stage"] == "character"
    assert events[4]["name"] == "张雪峰"
    assert events[5]["ok"] is True
    assert events[5]["name"] == "张雪峰"
    assert events[-1]["ok"] is True
    assert events[-1]["stage"] == "refine"
    assert events[-1]["added"] == 1


def test_progress_events_character_failure(monkeypatch):
    queue = [WORLD_JSON, "bad json", "bad json", CHAR2_JSON, REFINE_JSON]
    fake_llm, calls = _queue_fake(queue)
    monkeypatch.setattr(importer.llm, "chat_messages", fake_llm)

    events = []
    story, characters, entries = asyncio.run(
        importer.extract(PROMPT, "", progress=events.append)
    )
    char_results = [e for e in events if e["event"] == "result" and e["stage"] == "character"]
    assert len(char_results) == 2
    assert char_results[0]["ok"] is False
    assert char_results[0]["name"] == "张雪峰"
    assert char_results[0]["attempts"] == importer.LLM_RETRIES
    assert "AI 解析失败" in char_results[0]["error"]
    assert char_results[1]["ok"] is True
    assert char_results[1]["attempts"] == 1


def test_progress_events_llm_error_attempts(monkeypatch):
    calls = []

    async def fake_llm(messages, **kw):
        calls.append(messages)
        content = messages[1]["content"]
        if content.startswith("角色名称提示") and "请提取角色" not in content:
            return WORLD_JSON
        raise llm.LLMError("模型未返回内容")

    monkeypatch.setattr(importer.llm, "chat_messages", fake_llm)
    events = []
    with pytest.raises(ValueError, match="未能提取任何 NPC"):
        asyncio.run(importer.extract(PROMPT, "", retries=3, progress=events.append))
    char_fails = [e for e in events if e["event"] == "result" and not e["ok"]]
    assert len(char_fails) == 2
    assert char_fails[0]["attempts"] == 3
    assert "模型未返回内容" in char_fails[0]["error"]


def test_extract_retries_passed_through(monkeypatch):

    async def fake_llm(messages, **kw):
        return "bad json"

    monkeypatch.setattr(importer.llm, "chat_messages", fake_llm)

    captured = {}
    real_call = importer._llm_call_json

    async def spy(messages, parse, retries=None, progress=None):
        captured["retries"] = retries
        return await real_call(messages, parse, retries, progress)

    monkeypatch.setattr(importer, "_llm_call_json", spy)
    with pytest.raises(ValueError, match="AI 解析失败"):
        asyncio.run(importer.extract(PROMPT, "", retries=4))
    assert captured["retries"] == 4

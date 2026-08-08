import asyncio

import pytest

from app.services import importer

PROMPT = "你是张雪峰，考研名师。\n\n## 世界观\n故事发生在神州大陆，修仙者与凡人共存。\n\n## 说话风格\n用东北大哥语气。"


def _valid_json_text() -> str:
    return """```json
{
  "characters": [
    {
      "name": "张雪峰",
      "description": "考研名师",
      "personality": "东北大哥语气，快节奏段子化",
      "scenario": "普通家庭孩子来咨询志愿填报",
      "first_mes": "你好，我是张雪峰。",
      "mes_example": "",
      "system_prompt": "不跳出角色",
      "post_history_instructions": "不要跳出角色",
      "tags": ["导师", "志愿填报"]
    },
    {
      "name": "马老师",
      "description": "职场导师",
      "personality": "犀利毒舌",
      "scenario": "",
      "first_mes": "我是马老师。",
      "mes_example": "",
      "system_prompt": "",
      "post_history_instructions": "",
      "tags": ["导师"]
    }
  ],
  "lorebook": [
    {
      "name": "神州大陆",
      "keys": ["神州大陆", "修仙者"],
      "content": "故事发生在神州大陆，修仙者与凡人共存。",
      "constant": false,
      "selective": false,
      "position": "after_char"
    }
  ]
}
```"""


def test_strip_fences():
    assert importer._strip_fences("```json\n{\"a\": 1}\n```") == '{"a": 1}'
    assert importer._strip_fences('{"a": 1}') == '{"a": 1}'


def test_parse_response_fields():
    characters, entries = importer.parse_response(_valid_json_text(), "name_hint", PROMPT)
    assert len(characters) == 2
    card = characters[0]
    assert card.id == ""
    assert card.name == "张雪峰"
    assert card.personality.startswith("东北大哥语气")
    assert card.first_mes
    assert card.tags == ["导师", "志愿填报"]
    assert PROMPT in card.creator_notes
    assert characters[1].name == "马老师"
    assert len(entries) == 1
    assert entries[0].name == "神州大陆"
    assert entries[0].keys == ["神州大陆", "修仙者"]
    assert entries[0].position == "after_char"
    assert entries[0].id == ""


def test_parse_response_single_dict_characters():
    text = '{"characters": {"name": "诸葛亮", "tags": ["军师"]}, "lorebook": []}'
    characters, entries = importer.parse_response(text, "", PROMPT)
    assert len(characters) == 1
    assert characters[0].name == "诸葛亮"
    assert entries == []


def test_parse_response_missing_fields_fallbacks():
    characters, entries = importer.parse_response('{"characters": [{"name": "  "}]}', "诸葛亮", PROMPT)
    assert len(characters) == 1
    assert characters[0].name == "诸葛亮"
    assert characters[0].personality == ""
    assert characters[0].tags == []
    assert entries == []


def test_parse_response_missing_characters_returns_empty():
    characters, entries = importer.parse_response('{"lorebook": []}', "", PROMPT)
    assert characters == []
    assert entries == []


def test_parse_response_invalid_json():
    with pytest.raises(ValueError):
        importer.parse_response("not json at all", "", PROMPT)


def test_extract_retry_then_success(monkeypatch):
    calls = []

    async def fake_llm(messages, **kw):
        calls.append(kw.get("json_mode"))
        if len(calls) == 1:
            return "bad json"
        return _valid_json_text()

    monkeypatch.setattr(importer.llm, "chat_messages", fake_llm)

    async def run():
        return await importer.extract(PROMPT, "")

    characters, entries = asyncio.run(run())
    assert len(calls) == 2
    assert calls[0] is True and calls[1] is True
    assert len(characters) == 2
    assert characters[0].name == "张雪峰"
    assert len(entries) == 1


def test_extract_failure_after_two_attempts(monkeypatch):
    calls = []

    async def fake_llm(messages, **kw):
        calls.append(1)
        return "still not json"

    monkeypatch.setattr(importer.llm, "chat_messages", fake_llm)

    async def run():
        return await importer.extract(PROMPT, "")

    with pytest.raises(ValueError):
        asyncio.run(run())
    assert len(calls) == 2


def test_extract_empty_prompt_rejected():
    with pytest.raises(ValueError):
        asyncio.run(importer.extract("  "))

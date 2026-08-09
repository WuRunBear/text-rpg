import json
import logging
import re
from typing import Any, AsyncIterator

from app.config import get_settings
from app.models.lorebook import LorebookEntry
from app.models.npc import Npc
from app.services import llm

logger = logging.getLogger(__name__)

LLM_RETRIES = 2
LLM_TEMPERATURE = 0.2
LLM_MAX_TOKENS = 4000

WORLD_PROMPT = """你是一个叙事设定解析器。请先分析用户提供的设定提示词的整体世界观。

只输出 JSON 对象，不要输出任何其他文字。JSON 结构如下：

{
  "lorebook": [
    {
      "name": "条目名称",
      "keys": ["2-5个触发关键词，用原文出现过的专有名词"],
      "content": "该条目的设定内容，第三人称描述，保留原文关键细节",
      "constant": false,
      "selective": false,
      "position": "after_char"
    }
  ],
  "character_names": ["提示词中出现过的所有角色名称"]
}

要求：
- 世界设定、地点、物品、势力、组织、特殊规则等拆分为独立 lorebook 条目，每条聚焦一个主题；没有可拆分内容时输出空数组 []
- character_names 必须列出提示词中出现的所有角色名称（至少 1 个），即使只是被提到
- 内容必须基于原文，保留关键细节，不要编造原文没有的事实
- position 只能是 "before_char" 或 "after_char"
"""

CHARACTER_PROMPT = """你是一个叙事设定解析器。请从设定提示词中提取指定人物的完整设定，生成一张 NPC 卡（人物库条目，供故事 cast 引用）。

只输出 JSON 对象，不要输出任何其他文字。JSON 结构如下：

{
  "name": "人物名",
  "role": "惯用身份（如军师、门卫；原文没有则为空字符串）",
  "description": "一句话人物描述",
  "personality": "性格、说话风格、扮演规则（完整保留原文相关段落）",
  "scenario": "世界场景/开局设定",
  "first_mes": "开场白（原文没有就根据人设创作一句贴合语气的话，不要空）",
  "mes_example": "示例对话（原文有则提取，没有则为空字符串）",
  "system_prompt": "无法归入上述字段的全局指令（免责声明、meta 规则、诚实边界等）",
  "post_history_instructions": "历史末尾追加指令（如\\"不要跳出角色\\"），没有则为空字符串",
  "tags": ["2-5个简短标签"]
}

要求：
- 只提取指定人物的设定，该人物的 personality 完整保留原文相关段落，不要包含或合并其他角色的内容
- 内容必须基于原文，保留关键细节，不要编造原文没有的事实
"""

REFINE_PROMPT = """你是一个叙事设定解析器。用户提供了一份设定提示词，并已提取出部分世界书条目和 NPC 卡。请从提示词中找出尚未覆盖的、与人物关系、关键事件、隐藏设定相关的内容，补充为新的世界书条目。

只输出 JSON 对象，不要输出任何其他文字。JSON 结构如下：

{
  "lorebook": [
    {
      "name": "条目名称",
      "keys": ["2-5个触发关键词，用原文出现过的专有名词"],
      "content": "该条目的设定内容，第三人称描述，保留原文关键细节",
      "constant": false,
      "selective": false,
      "position": "after_char"
    }
  ]
}

要求：
- 只补充已有条目没有覆盖的新内容（人物关系、关键事件、隐藏设定等），不要重复已有条目
- 没有新内容时输出空数组 []
- 内容必须基于原文，保留关键细节，不要编造原文没有的事实
- position 只能是 "before_char" 或 "after_char"
"""


def _strip_fences(text: str) -> str:
    text = text.strip()
    m = re.match(r"^```(?:json)?\s*(.*?)\s*```$", text, re.DOTALL)
    if m:
        return m.group(1).strip()
    return text


def _parse_character(char_data: dict[str, Any], name_hint: str, raw_prompt: str) -> Npc:
    name = str(char_data.get("name") or "").strip()
    name = name or (str(name_hint).strip() or "自定义角色")
    tags = char_data.get("tags")
    if not isinstance(tags, list):
        tags = []
    return Npc(
        id="",
        name=name[:50],
        role=str(char_data.get("role") or "").strip()[:50],
        description=str(char_data.get("description") or "").strip(),
        personality=str(char_data.get("personality") or "").strip(),
        scenario=str(char_data.get("scenario") or "").strip(),
        first_mes=str(char_data.get("first_mes") or "").strip(),
        mes_example=str(char_data.get("mes_example") or "").strip(),
        system_prompt=str(char_data.get("system_prompt") or "").strip(),
        post_history_instructions=str(char_data.get("post_history_instructions") or "").strip(),
        creator_notes=f"从设定提示词导入，原始提示词全文备份：\n{raw_prompt}",
        alternate_greetings=[],
        tags=[str(t).strip()[:30] for t in tags if str(t).strip()][:5],
        avatar_img="",
        extensions={},
    )


def _parse_lorebook_item(item: dict[str, Any]) -> LorebookEntry | None:
    if not isinstance(item, dict):
        return None
    keys = item.get("keys")
    if not isinstance(keys, list):
        keys = []
    keys = [str(k).strip() for k in keys if str(k).strip()][:5]
    name = str(item.get("name") or "").strip()[:50]
    content = str(item.get("content") or "").strip()
    if not name or not content:
        return None
    position = item.get("position")
    if position not in ("before_char", "after_char"):
        position = "after_char"
    return LorebookEntry(
        id="",
        name=name,
        keys=keys,
        content=content,
        enabled=True,
        constant=bool(item.get("constant")),
        selective=bool(item.get("selective")),
        priority=0,
        insertion_order=0,
        position=position,
        recursive=False,
    )


def _parse_lorebook(data: dict[str, Any], limit: int) -> list[LorebookEntry]:
    raw_entries = data.get("lorebook")
    if not isinstance(raw_entries, list):
        return []
    entries = []
    for item in raw_entries[:limit]:
        entry = _parse_lorebook_item(item)
        if entry is not None:
            entries.append(entry)
    return entries


def _parse_character_names(data: dict[str, Any], limit: int) -> list[str]:
    raw = data.get("character_names")
    if not isinstance(raw, list):
        return []
    names = []
    for item in raw[:limit]:
        name = str(item or "").strip()[:50]
        if name and name not in names:
            names.append(name)
    return names


def parse_world_response(
    text: str, limit_lore: int, limit_characters: int
) -> tuple[list[LorebookEntry], list[str]]:
    text = _strip_fences(text)
    data = json.loads(text)
    if not isinstance(data, dict):
        raise ValueError("解析结果不是 JSON 对象")
    return _parse_lorebook(data, limit_lore), _parse_character_names(data, limit_characters)


def parse_character_response(
    text: str, name_hint: str, raw_prompt: str
) -> Npc:
    text = _strip_fences(text)
    data = json.loads(text)
    if not isinstance(data, dict):
        raise ValueError("解析结果不是 JSON 对象")
    return _parse_character(data, name_hint, raw_prompt)


def parse_refine_response(text: str, limit: int) -> list[LorebookEntry]:
    text = _strip_fences(text)
    data = json.loads(text)
    if not isinstance(data, dict):
        raise ValueError("解析结果不是 JSON 对象")
    return _parse_lorebook(data, limit)


def parse_response(
    text: str, name_hint: str, raw_prompt: str, limit_lore: int, limit_characters: int
) -> tuple[list[Npc], list[LorebookEntry]]:
    text = _strip_fences(text)
    data = json.loads(text)
    if not isinstance(data, dict):
        raise ValueError("解析结果不是 JSON 对象")
    raw_chars = data.get("characters")
    if isinstance(raw_chars, dict):
        raw_chars = [raw_chars]
    if not isinstance(raw_chars, list):
        return [], _parse_lorebook(data, limit_lore)
    characters = [
        _parse_character(item, name_hint, raw_prompt)
        for item in raw_chars[:limit_characters]
        if isinstance(item, dict)
    ]
    return characters, _parse_lorebook(data, limit_lore)


def merge_lorebook(
    existing: list[LorebookEntry], additions: list[LorebookEntry], limit: int
) -> list[LorebookEntry]:
    merged = list(existing)
    seen = {e.name for e in merged}
    for entry in additions:
        if entry.name in seen:
            continue
        seen.add(entry.name)
        merged.append(entry)
    return merged[:limit]


async def _llm_call_json(messages: list[dict], parse) -> Any:
    last_error: Exception | None = None
    for _ in range(LLM_RETRIES):
        try:
            content = await llm.chat_messages(
                messages,
                temperature=LLM_TEMPERATURE,
                max_tokens=LLM_MAX_TOKENS,
                json_mode=True,
            )
            return parse(content)
        except (json.JSONDecodeError, ValueError) as e:
            last_error = e
        except llm.LLMError:
            raise
    raise ValueError(f"AI 解析失败（重试 {LLM_RETRIES} 次）：{last_error}")


async def _extract_gen(
    prompt: str,
    name_hint: str,
    exclude_names: list[str],
    exclude_lorebook_names: list[str],
    max_characters: int,
    max_lore_entries: int,
) -> AsyncIterator[tuple[str, Any]]:
    user_text = f"角色名称提示（可选，与原文冲突时以原文为准）：{name_hint}\n\n以下是设定提示词原文：\n\n{prompt}"
    if exclude_names:
        user_text += (
            f"\n\n已提取角色：{'、'.join(exclude_names)}。"
            "请在 character_names 中列出尚未提取的其他角色（如有）。"
        )
    if exclude_lorebook_names:
        user_text += (
            f"\n\n已存在的世界书条目：{'、'.join(exclude_lorebook_names)}。"
            "lorebook 中不要重复提取这些条目。"
        )

    lorebook, character_names = await _llm_call_json(
        [{"role": "system", "content": WORLD_PROMPT}, {"role": "user", "content": user_text}],
        lambda t: parse_world_response(t, max_lore_entries, max_characters),
    )
    for entry in lorebook:
        yield "lorebook", entry

    pending = [n for n in character_names if n not in exclude_names]

    if not pending and not exclude_names:
        lorebook, character_names = await _llm_call_json(
            [
                {"role": "system", "content": WORLD_PROMPT},
                {"role": "user", "content": user_text + "\n\n注意：character_names 必须列出提示词中至少一个角色名称。"},
            ],
            lambda t: parse_world_response(t, max_lore_entries, max_characters),
        )
        for entry in lorebook:
            yield "lorebook", entry
        pending = [n for n in character_names if n not in exclude_names]

    if not pending:
        pending = [name_hint or "自定义角色"]

    world_summary = "\n".join(f"- {e.name}：{e.content}" for e in lorebook)
    character_prompt_base = (
        f"角色名称提示（可选）：{name_hint}\n\n"
        f"已提取的世界观：\n{world_summary or '（无）'}\n\n"
        f"以下是设定提示词原文：\n\n{prompt}\n\n"
    )

    for name in pending:
        char_user = character_prompt_base + f"请提取角色「{name}」的完整设定。"
        try:
            card = await _llm_call_json(
                [
                    {"role": "system", "content": CHARACTER_PROMPT},
                    {"role": "user", "content": char_user},
                ],
                lambda t: parse_character_response(t, name, prompt),
            )
            yield "character", card
        except (ValueError, llm.LLMError) as e:
            logger.warning("角色「%s」提取失败，已跳过（下次运行将重试）：%s", name, e)
            continue


async def extract_stream(
    prompt: str,
    name_hint: str = "",
    exclude_names: list[str] | None = None,
    exclude_lorebook_names: list[str] | None = None,
    max_characters: int | None = None,
    max_lore_entries: int | None = None,
) -> AsyncIterator[tuple[str, Any]]:
    if not prompt.strip():
        raise ValueError("设定提示词不能为空")
    settings = get_settings()
    max_chars = max_characters or settings.import_max_characters
    max_lore = max_lore_entries or settings.import_max_lore_entries
    character_names_seen: set[str] = set()
    lorebook_names_seen: set[str] = set(exclude_lorebook_names or [])
    characters: list[Npc] = []
    entries: list[LorebookEntry] = []

    async for event, item in _extract_gen(
        prompt,
        name_hint,
        list(exclude_names or []),
        list(lorebook_names_seen),
        max_chars,
        max_lore,
    ):
        if event == "character":
            if item.name in character_names_seen:
                continue
            character_names_seen.add(item.name)
            characters.append(item)
        else:
            if item.name in lorebook_names_seen:
                continue
            lorebook_names_seen.add(item.name)
            entries.append(item)
        yield event, item

    if characters:
        try:
            world_summary = "\n".join(f"- {e.name}：{e.content}" for e in entries)
            cards_summary = "\n".join(
                f"- {c.name}：{c.personality[:80]}" for c in characters
            )
            refine_user = (
                f"已有世界书条目：\n{world_summary or '（无）'}\n\n"
                f"已提取的 NPC：\n{cards_summary}\n\n"
                f"以下是设定提示词原文：\n\n{prompt}\n\n"
                f"请补充尚未覆盖的人物关系、关键事件、隐藏设定等世界书条目。"
                + (
                    f"\n注意：已有条目 {'、'.join(lorebook_names_seen)} 不要重复提取。"
                    if lorebook_names_seen
                    else ""
                )
            )
            additions = await _llm_call_json(
                [{"role": "system", "content": REFINE_PROMPT}, {"role": "user", "content": refine_user}],
                lambda t: parse_refine_response(t, max_lore),
            )
            for entry in merge_lorebook(entries, additions, max_lore)[len(entries):]:
                if entry.name in lorebook_names_seen:
                    continue
                lorebook_names_seen.add(entry.name)
                yield "lorebook", entry
        except (ValueError, llm.LLMError) as e:
            logger.warning("世界书补充提取失败，忽略：%s", e)


async def extract(
    prompt: str,
    name_hint: str = "",
    exclude_names: list[str] | None = None,
    exclude_lorebook_names: list[str] | None = None,
    max_characters: int | None = None,
    max_lore_entries: int | None = None,
) -> tuple[list[Npc], list[LorebookEntry]]:
    characters: list[Npc] = []
    entries: list[LorebookEntry] = []
    async for event, item in extract_stream(
        prompt,
        name_hint,
        exclude_names,
        exclude_lorebook_names,
        max_characters,
        max_lore_entries,
    ):
        if event == "character":
            characters.append(item)
        else:
            entries.append(item)

    if not characters:
        raise ValueError("未能提取任何 NPC")

    return characters, entries

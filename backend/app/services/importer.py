import json
import logging
import re
from typing import Any, AsyncIterator, Callable

from app.config import get_settings
from app.models.lorebook import LorebookEntry
from app.models.npc import Npc
from app.models.story import NpcRole, Story
from app.services import llm

logger = logging.getLogger(__name__)

ProgressFn = Callable[[dict], None]

LLM_RETRIES = 2
LLM_TEMPERATURE = 0.2
LLM_MAX_TOKENS = 4000


class _TaskProgress:
    """为 progress 事件注入 stage/name 上下文，并累计尝试次数。"""

    def __init__(self, progress: ProgressFn | None, stage: str, name: str = ""):
        self.progress = progress
        self.stage = stage
        self.name = name
        self.attempts = 0

    def __call__(self, event: dict) -> None:
        if event.get("event") == "attempt":
            self.attempts += 1
            event = {**event, "stage": self.stage, "name": self.name}
        if self.progress is not None:
            self.progress(event)


def _emit(progress: ProgressFn | None, event: dict) -> None:
    if progress is not None:
        progress(event)

WORLD_PROMPT = """你是一个叙事设定解析器。请先分析用户提供的设定提示词，提取故事框架与整体世界观。

只输出 JSON 对象，不要输出任何其他文字。JSON 结构如下：

{
  "story": {
    "title": "故事标题（概括核心设定，如《雾都迷案》）",
    "mode": "novel 或 rpg（提示词含玩家行动/选择/游戏机制则 rpg，偏叙事文风则 novel）",
    "viewpoint": "protagonist 或 director",
    "genre": "题材（如悬疑、玄幻、科幻）",
    "style": "文风（如冷峻克制、诙谐轻松）",
    "world_setting": "用 2-3 句话精炼概括整体世界观",
    "opening": "用叙事口吻写一段开场（第二人称或第三人称）",
    "protagonist": "主角名（rpg 模式；原文没有则为空字符串）"
  },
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
- story.world_setting 与 lorebook 条目互补：前者是精炼概括，后者保留细节
- character_names 必须列出提示词中出现的所有角色名称（至少 1 个），即使只是被提到
- 内容必须基于原文，保留关键细节，不要编造原文没有的事实
- mode 只能是 "novel" 或 "rpg"，viewpoint 只能是 "protagonist" 或 "director"，position 只能是 "before_char" 或 "after_char"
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


def _parse_story(data: dict[str, Any], entries: list[LorebookEntry]) -> Story:
    raw = data.get("story")
    if not isinstance(raw, dict):
        raw = {}
    title = str(raw.get("title") or "").strip()[:50] or "未命名故事"
    mode = raw.get("mode")
    if mode not in ("novel", "rpg"):
        mode = "rpg"
    viewpoint = raw.get("viewpoint")
    if viewpoint not in ("protagonist", "director"):
        viewpoint = "protagonist"
    world_setting = str(raw.get("world_setting") or "").strip()
    if not world_setting and entries:
        world_setting = "；".join(e.content for e in entries[:3])
    return Story(
        id="",
        title=title,
        mode=mode,
        viewpoint=viewpoint,
        genre=str(raw.get("genre") or "").strip()[:50],
        style=str(raw.get("style") or "").strip(),
        opening=str(raw.get("opening") or "").strip(),
        protagonist=str(raw.get("protagonist") or "").strip()[:50],
        world_setting=world_setting,
        cast=[],
        lorebook_entry_ids=[],
        tags=[],
    )


def parse_world_response(
    text: str, limit_lore: int, limit_characters: int
) -> tuple[Story, list[LorebookEntry], list[str]]:
    text = _strip_fences(text)
    data = json.loads(text)
    if not isinstance(data, dict):
        raise ValueError("解析结果不是 JSON 对象")
    entries = _parse_lorebook(data, limit_lore)
    story = _parse_story(data, entries)
    return story, entries, _parse_character_names(data, limit_characters)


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


async def _llm_call_json(
    messages: list[dict],
    parse,
    retries: int | None = None,
    progress: ProgressFn | None = None,
) -> Any:
    retries = retries if retries is not None else LLM_RETRIES
    last_error: Exception | None = None
    for i in range(retries):
        if progress is not None:
            progress({"event": "attempt", "attempt": i + 1, "retries": retries})
        try:
            content = await llm.chat_messages(
                messages,
                temperature=LLM_TEMPERATURE,
                max_tokens=LLM_MAX_TOKENS,
                json_mode=True,
            )
            return parse(content)
        except (json.JSONDecodeError, ValueError, llm.LLMError) as e:
            last_error = e
    raise ValueError(f"AI 解析失败（重试 {retries} 次）：{last_error}")


async def _extract_gen(
    prompt: str,
    name_hint: str,
    exclude_names: list[str],
    exclude_lorebook_names: list[str],
    max_characters: int,
    max_lore_entries: int,
    retries: int | None = None,
    progress: ProgressFn | None = None,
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

    tp_world = _TaskProgress(progress, "world")
    _emit(
        progress,
        {"event": "stage", "stage": "world", "message": "正在分析世界观、故事框架与角色名单…"},
    )
    try:
        story, lorebook, character_names = await _llm_call_json(
            [{"role": "system", "content": WORLD_PROMPT}, {"role": "user", "content": user_text}],
            lambda t: parse_world_response(t, max_lore_entries, max_characters),
            retries=retries,
            progress=tp_world,
        )
        pending = [n for n in character_names if n not in exclude_names]

        if not pending and not exclude_names:
            story, lorebook, character_names = await _llm_call_json(
                [
                    {"role": "system", "content": WORLD_PROMPT},
                    {"role": "user", "content": user_text + "\n\n注意：character_names 必须列出提示词中至少一个角色名称。"},
                ],
                lambda t: parse_world_response(t, max_lore_entries, max_characters),
                retries=retries,
                progress=tp_world,
            )
            pending = [n for n in character_names if n not in exclude_names]
    except (ValueError, llm.LLMError) as e:
        _emit(
            progress,
            {"event": "result", "stage": "world", "ok": False,
             "attempts": tp_world.attempts, "error": str(e)},
        )
        raise
    _emit(
        progress,
        {"event": "result", "stage": "world", "ok": True,
         "attempts": tp_world.attempts, "names": len(character_names)},
    )
    yield "story", story
    for entry in lorebook:
        yield "lorebook", entry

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
        tp_char = _TaskProgress(progress, "character", name)
        _emit(
            progress,
            {"event": "stage", "stage": "character", "name": name,
             "message": f"正在提取角色「{name}」的完整设定…"},
        )
        try:
            card = await _llm_call_json(
                [
                    {"role": "system", "content": CHARACTER_PROMPT},
                    {"role": "user", "content": char_user},
                ],
                lambda t: parse_character_response(t, name, prompt),
                retries=retries,
                progress=tp_char,
            )
        except (ValueError, llm.LLMError) as e:
            _emit(
                progress,
                {"event": "result", "stage": "character", "name": name, "ok": False,
                 "attempts": tp_char.attempts, "error": str(e)},
            )
            logger.warning("角色「%s」提取失败，已跳过（下次运行将重试）：%s", name, e)
            continue
        _emit(
            progress,
            {"event": "result", "stage": "character", "name": name, "ok": True,
             "attempts": tp_char.attempts},
        )
        yield "character", card


async def extract_stream(
    prompt: str,
    name_hint: str = "",
    exclude_names: list[str] | None = None,
    exclude_lorebook_names: list[str] | None = None,
    max_characters: int | None = None,
    max_lore_entries: int | None = None,
    retries: int | None = None,
    progress: ProgressFn | None = None,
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
    story: Story | None = None

    async for event, item in _extract_gen(
        prompt,
        name_hint,
        list(exclude_names or []),
        list(lorebook_names_seen),
        max_chars,
        max_lore,
        retries,
        progress,
    ):
        if event == "story":
            if story is None:
                story = item
                yield "story", item
            continue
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
        tp_refine = _TaskProgress(progress, "refine")
        _emit(
            progress,
            {"event": "stage", "stage": "refine", "message": "正在补充人物关系与隐藏设定…"},
        )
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
                retries=retries,
                progress=tp_refine,
            )
            added = 0
            for entry in merge_lorebook(entries, additions, max_lore)[len(entries):]:
                if entry.name in lorebook_names_seen:
                    continue
                lorebook_names_seen.add(entry.name)
                entries.append(entry)
                added += 1
                yield "lorebook", entry
        except (ValueError, llm.LLMError) as e:
            _emit(
                progress,
                {"event": "result", "stage": "refine", "ok": False,
                 "attempts": tp_refine.attempts, "error": str(e)},
            )
            logger.warning("世界书补充提取失败，忽略：%s", e)
        else:
            _emit(
                progress,
                {"event": "result", "stage": "refine", "ok": True,
                 "attempts": tp_refine.attempts, "added": added},
            )

    if story is not None:
        story.cast = [
            NpcRole(npc_id=c.name, role=c.role or "", intro=c.description or "")
            for c in characters
        ]
        story.lorebook_entry_ids = [e.name for e in entries]


async def extract(
    prompt: str,
    name_hint: str = "",
    exclude_names: list[str] | None = None,
    exclude_lorebook_names: list[str] | None = None,
    max_characters: int | None = None,
    max_lore_entries: int | None = None,
    retries: int | None = None,
    progress: ProgressFn | None = None,
) -> tuple[Story, list[Npc], list[LorebookEntry]]:
    story: Story | None = None
    characters: list[Npc] = []
    entries: list[LorebookEntry] = []
    async for event, item in extract_stream(
        prompt,
        name_hint,
        exclude_names,
        exclude_lorebook_names,
        max_characters,
        max_lore_entries,
        retries,
        progress,
    ):
        if event == "story":
            story = item
        elif event == "character":
            characters.append(item)
        else:
            entries.append(item)

    if not characters:
        raise ValueError("未能提取任何 NPC")
    if story is None:
        raise ValueError("未能提取故事框架")

    return story, characters, entries

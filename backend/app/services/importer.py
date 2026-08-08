import json
import re
from typing import Any

from app.models.character import CharacterCard
from app.models.lorebook import LorebookEntry
from app.services import llm

MAX_LORE_ENTRIES = 8

EXTRACTION_PROMPT = """你是一个角色扮演设定解析器。请把用户提供的设定提示词解析为结构化 JSON，用于生成角色卡与世界书条目。

提示词可能定义了一个或多个角色，以及整体的世界观设定。请把提示词中出现过的所有角色都拆出来，每个角色一张角色卡；角色之间的关系、组织、地点、物品、势力、特殊规则等拆为独立的世界书条目。

只输出 JSON 对象，不要输出任何其他文字。JSON 结构如下：

{
  "characters": [
    {
      "name": "角色名",
      "description": "一句话角色描述",
      "personality": "性格、说话风格、扮演规则（完整保留原文相关段落）",
      "scenario": "世界场景/开局设定",
      "first_mes": "开场白（原文没有就根据人设创作一句贴合语气的话，不要空）",
      "mes_example": "示例对话（原文有则提取，没有则为空字符串）",
      "system_prompt": "无法归入上述字段的全局指令（免责声明、meta 规则、诚实边界等）",
      "post_history_instructions": "历史末尾追加指令（如\"不要跳出角色\"），没有则为空字符串",
      "tags": ["2-5个简短标签"]
    }
  ],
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
- characters 必须包含提示词中出现的所有角色（至少 1 个）；每个角色的 personality 完整保留该角色相关段落，不要合并到其他角色
- 世界设定、角色背景故事、人际关系、地点、物品、势力、特殊规则等拆分为独立 lorebook 条目，每条聚焦一个主题
- lorebook 不超过 8 条；没有可拆分内容时输出空数组 []
- 内容必须基于原文，保留关键细节，不要编造原文没有的事实
- position 只能是 "before_char" 或 "after_char"
"""


def _strip_fences(text: str) -> str:
    text = text.strip()
    m = re.match(r"^```(?:json)?\s*(.*?)\s*```$", text, re.DOTALL)
    if m:
        return m.group(1).strip()
    return text


def _parse_character(char_data: dict[str, Any], name_hint: str, raw_prompt: str) -> CharacterCard:
    name = str(char_data.get("name") or "").strip()
    name = name or (str(name_hint).strip() or "自定义角色")
    tags = char_data.get("tags")
    if not isinstance(tags, list):
        tags = []
    return CharacterCard(
        id="",
        name=name[:50],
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


def _parse_characters(data: dict[str, Any], name_hint: str, raw_prompt: str) -> list[CharacterCard]:
    raw_chars = data.get("characters")
    if isinstance(raw_chars, dict):
        raw_chars = [raw_chars]
    if not isinstance(raw_chars, list):
        return []
    characters = []
    for item in raw_chars:
        if not isinstance(item, dict):
            continue
        characters.append(_parse_character(item, name_hint, raw_prompt))
    return characters


def _parse_lorebook(data: dict[str, Any]) -> list[LorebookEntry]:
    raw_entries = data.get("lorebook")
    if not isinstance(raw_entries, list):
        return []
    entries = []
    for item in raw_entries[:MAX_LORE_ENTRIES]:
        if not isinstance(item, dict):
            continue
        keys = item.get("keys")
        if not isinstance(keys, list):
            keys = []
        keys = [str(k).strip() for k in keys if str(k).strip()][:5]
        name = str(item.get("name") or "").strip()[:50]
        content = str(item.get("content") or "").strip()
        if not name or not content:
            continue
        position = item.get("position")
        if position not in ("before_char", "after_char"):
            position = "after_char"
        entries.append(
            LorebookEntry(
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
        )
    return entries


def parse_response(
    text: str, name_hint: str, raw_prompt: str
) -> tuple[list[CharacterCard], list[LorebookEntry]]:
    text = _strip_fences(text)
    data = json.loads(text)
    if not isinstance(data, dict):
        raise ValueError("解析结果不是 JSON 对象")
    characters = _parse_characters(data, name_hint, raw_prompt)
    lorebook = _parse_lorebook(data)
    return characters, lorebook


async def extract(
    prompt: str, name_hint: str = ""
) -> tuple[list[CharacterCard], list[LorebookEntry]]:
    if not prompt.strip():
        raise ValueError("设定提示词不能为空")
    user_text = f"角色名称提示（可选，与原文冲突时以原文为准）：{name_hint}\n\n以下是设定提示词原文：\n\n{prompt}"
    messages = [
        {"role": "system", "content": EXTRACTION_PROMPT},
        {"role": "user", "content": user_text},
    ]
    last_error: Exception | None = None
    for attempt in range(2):
        try:
            content = await llm.chat_messages(
                messages,
                temperature=0.2,
                max_tokens=4000,
                json_mode=True,
            )
            return parse_response(content, name_hint, prompt)
        except (json.JSONDecodeError, ValueError) as e:
            last_error = e
        except llm.LLMError as e:
            raise
    raise ValueError(f"AI 解析失败（重试 2 次）：{last_error}")

import json
import logging
import re

from app.models.game_state import GameState
from app.models.session import Session

logger = logging.getLogger(__name__)

STATE_UPDATE_SYSTEM_PROMPT = (
    "你是文字冒险游戏的状态管理员。请根据旧状态与最新剧情段，更新游戏状态。"
    "只输出 JSON 对象，结构如下："
    '{"variables": {"属性名": 值}, "goals": [{"id": 1, "description": "目标描述", "status": false}], '
    '"current_location": "当前位置", "inventory": ["物品"]}'
    "要求：variables 只保留对后续推进有用的属性；goals 保留未完成目标并追加新目标；"
    "不要输出其他文字。"
)

STATE_UPDATE_MAX_TOKENS = 800

_FENCE_PATTERN = re.compile(r"^```(?:json)?\s*(.*?)\s*```$", re.DOTALL)


def _strip_fences(text: str) -> str:
    text = text.strip()
    m = _FENCE_PATTERN.match(text)
    if m:
        return m.group(1).strip()
    return text


def parse_state(text: str, old: GameState) -> GameState:
    text = _strip_fences(text)
    data = json.loads(text)
    if not isinstance(data, dict):
        raise ValueError("状态解析结果不是 JSON 对象")
    variables = data.get("variables")
    if not isinstance(variables, dict):
        variables = {}
    goals_raw = data.get("goals")
    goals = []
    if isinstance(goals_raw, list):
        for i, item in enumerate(goals_raw):
            if not isinstance(item, dict):
                continue
            description = str(item.get("description") or "").strip()
            if not description:
                continue
            goals.append(
                {
                    "id": item.get("id", i + 1),
                    "description": description,
                    "status": bool(item.get("status")),
                }
            )
    current_location = str(data.get("current_location") or "").strip()
    inventory_raw = data.get("inventory")
    inventory = (
        [str(x).strip() for x in inventory_raw if str(x).strip()]
        if isinstance(inventory_raw, list)
        else []
    )
    return GameState(
        variables=variables,
        goals=goals,
        current_location=current_location,
        inventory=inventory,
    )


async def update_game_state(
    session: Session,
    latest_content: str,
    llm_func,
    model: str | None = None,
) -> GameState:
    old = session.game_state or GameState()
    user_text = (
        f"旧状态：\n{old.model_dump(mode='json')}\n\n"
        f"最新剧情段：\n{latest_content}"
    )
    messages = [
        {"role": "system", "content": STATE_UPDATE_SYSTEM_PROMPT},
        {"role": "user", "content": user_text},
    ]
    try:
        content = await llm_func(
            messages, max_tokens=STATE_UPDATE_MAX_TOKENS, json_mode=True, model=model
        )
        new_state = parse_state(content, old)
    except Exception as e:
        logger.warning("RPG 状态更新失败，保留旧状态：%s", e)
        return old
    session.game_state = new_state
    return new_state

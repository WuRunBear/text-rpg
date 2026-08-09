import logging

from app.models.chat import ChatMessage
from app.models.game_state import GameState
from app.models.npc import Npc
from app.models.story import NpcRole, Story
from app.services import prompt_builder

logger = logging.getLogger(__name__)

CONTINUE_INSTRUCTION = {
    "novel": "请继续续写故事。",
    "rpg": "（继续推进剧情）",
}


def _system_instruction(story: Story) -> str:
    if story.mode == "rpg":
        lines = [
            f"你是文字冒险主持人，主持《{story.title}》。",
            f"世界观：{story.world_setting}",
        ]
        if story.protagonist:
            lines.append(f"主角：{story.protagonist}")
    else:
        lines = [
            f"你是小说家，续写《{story.title}》。",
            f"题材：{story.genre}",
            f"世界观：{story.world_setting}",
            f"文风：{story.style}",
        ]
    if story.viewpoint == "protagonist":
        lines.append("视角规则：第二人称「你」，始终围绕主角展开。")
    else:
        lines.append("视角规则：第三人称上帝视角，用户是导演，按用户指令推进剧情。")
    lines.append("你是叙述者，输出连贯的叙事段落，不要替用户做决定。")
    return "\n".join(line for line in lines if line.split("：", 1)[-1] or not line)


def _render_cast(cast: list[NpcRole], npc_personas: dict[str, Npc]) -> list[str]:
    lines = []
    for entry in cast:
        npc = npc_personas.get(entry.npc_id)
        if npc is None:
            continue
        role = entry.role or npc.role or "人物"
        lines.append(f"{npc.name}（{role}）：{npc.personality or npc.description or ''}")
    return [line.rstrip("：") for line in lines if line and not line.endswith("：")]


def _render_game_state(state: GameState) -> str:
    if not (state.variables or state.goals or state.current_location or state.inventory):
        return ""
    lines = ["【当前状态】"]
    if state.current_location:
        lines.append(f"位置：{state.current_location}")
    if state.inventory:
        lines.append(f"背包：{'、'.join(state.inventory)}")
    for key, value in state.variables.items():
        lines.append(f"{key}：{value}")
    active_goals = [g.description for g in state.goals if not g.status]
    if active_goals:
        lines.append(f"目标：{'；'.join(active_goals)}")
    return "\n".join(lines)


def _render_lore(lore_entries: list[tuple[str, str]]) -> str:
    return "\n\n".join(content for _, content in lore_entries)


def build_messages(
    story: Story,
    persona_name: str,
    persona: str,
    memory: str,
    lore_entries: list[tuple[str, str]],
    npc_personas: dict[str, Npc],
    game_state: GameState,
    history: list[ChatMessage],
    user_input: str,
    continue_flag: bool,
    max_context_tokens: int,
) -> list[dict]:
    blocks: list[str] = [story.system_prompt, _system_instruction(story)]

    cast_lines = _render_cast(story.cast, npc_personas)
    if cast_lines:
        blocks.append("\n".join(cast_lines))

    world = _render_lore(lore_entries)
    if world:
        blocks.append(world)

    if memory:
        blocks.append(f"故事摘要：\n{memory}")

    if story.mode == "rpg":
        state_text = _render_game_state(game_state)
        if state_text:
            blocks.append(state_text)

    user_content = (
        CONTINUE_INSTRUCTION[story.mode] if continue_flag else user_input
    )

    fixed_tokens = (
        sum(prompt_builder.estimate_message_tokens(b) for b in blocks if b)
        + prompt_builder.estimate_message_tokens(user_content)
        + prompt_builder.estimate_message_tokens(persona)
    )
    history_budget = max_context_tokens - fixed_tokens
    if history_budget < 0:
        logger.warning(
            "叙事上下文预算不足：固定区块占用 %d tokens，历史将被全部裁剪",
            fixed_tokens,
        )
    selected = prompt_builder._select_history(history, max(0, history_budget))

    messages: list[dict] = []
    if blocks:
        system_content = "\n\n".join(b for b in blocks if b).strip()
        if system_content:
            messages.append({"role": "system", "content": system_content})
    messages.extend(
        {"role": m.role, "content": m.content} for m in selected
    )
    if persona:
        messages.append(
            {"role": "user", "content": f"【你的身份】{persona_name or '用户'}：{persona}"}
        )
    messages.append({"role": "user", "content": user_content})
    if story.post_history_instructions:
        phi = story.post_history_instructions.strip()
        if phi:
            messages.append({"role": "system", "content": phi})
    return messages

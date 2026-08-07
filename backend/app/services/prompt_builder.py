import logging
import re
from datetime import datetime

from app.models.chat import ChatMessage
from app.models.character import CharacterCard

logger = logging.getLogger(__name__)

TOKEN_PER_MESSAGE_OVERHEAD = 4
MACRO_PATTERN = re.compile(r"\{\{([^{}]+)\}\}")


def estimate_tokens(text: str) -> int:
    return max(1, len(text) // 4)


def estimate_message_tokens(content: str) -> int:
    return estimate_tokens(content) + TOKEN_PER_MESSAGE_OVERHEAD


def render_macros(text: str, variables: dict[str, str], context: dict[str, str]) -> str:
    def repl(m: re.Match) -> str:
        key = m.group(1).strip()
        if key.startswith("var:"):
            return variables.get(key[4:].strip(), "")
        value = context.get(key)
        if value is None:
            logger.warning("未知宏被忽略: {{%s}}", key)
            return ""
        return value

    return MACRO_PATTERN.sub(repl, text)


def format_history(history: list[ChatMessage]) -> str:
    return "\n".join(f"{m.role}: {m.content}" for m in history)


def _select_history(
    history: list[ChatMessage], budget: int
) -> list[ChatMessage]:
    selected: list[ChatMessage] = []
    used = 0
    for m in reversed(history):
        t = estimate_message_tokens(m.content)
        if used + t > budget:
            break
        selected.append(m)
        used += t
    return list(reversed(selected))


def _parse_example(
    mes_example: str, context: dict[str, str], variables: dict[str, str]
) -> list[dict]:
    msgs: list[dict] = []
    for line in mes_example.splitlines():
        if line.startswith("{{user}}:"):
            msgs.append({"role": "user", "content": line[len("{{user}}:"):].strip()})
        elif line.startswith("{{char}}:"):
            msgs.append({"role": "assistant", "content": line[len("{{char}}:"):].strip()})
        elif msgs:
            msgs[-1]["content"] += "\n" + line.strip()
    for m in msgs:
        m["content"] = render_macros(m["content"], variables, context).strip()
    return [m for m in msgs if m["content"]]


def build_messages(
    character: CharacterCard,
    persona_name: str,
    persona: str,
    memory: str,
    lore_entries: list[tuple[str, str]],
    variables: dict[str, str],
    history: list[ChatMessage],
    user_input: str,
    max_context_tokens: int,
) -> list[dict]:
    now = datetime.now()
    base_context: dict[str, str] = {
        "char": character.name,
        "user": persona_name or "用户",
        "persona": persona,
        "description": character.description,
        "personality": character.personality,
        "scenario": character.scenario,
        "first_mes": character.first_mes,
        "world": "",
        "memory": memory,
        "history": "",
        "time": now.strftime("%H:%M"),
        "date": now.strftime("%Y-%m-%d"),
    }

    def build(history_text: str = "") -> tuple[list[str], list[dict]]:
        before = "\n\n".join(c for pos, c in lore_entries if pos == "before_char")
        after = "\n\n".join(c for pos, c in lore_entries if pos == "after_char")
        world = "\n\n".join(c for _, c in lore_entries)
        ctx = dict(base_context, history=history_text, world=world)
        blocks = [
            character.system_prompt,
            character.description,
            character.personality,
            character.scenario,
            before,
            memory,
            after,
        ]
        blocks = [
            render_macros(b, variables, ctx).strip()
            for b in blocks
            if b and b.strip()
        ]
        few_shot = _parse_example(character.mes_example, ctx, variables)
        return blocks, few_shot

    blocks, few_shot = build()
    fixed_tokens = (
        sum(estimate_message_tokens(b) for b in blocks)
        + sum(estimate_message_tokens(m["content"]) for m in few_shot)
        + estimate_message_tokens(user_input)
    )
    history_budget = max_context_tokens - fixed_tokens
    if history_budget < 0:
        logger.warning(
            "上下文预算不足：固定区块占用 %d tokens，历史将被全部裁剪",
            fixed_tokens,
        )
    selected = _select_history(history, max(0, history_budget))

    blocks, few_shot = build(history_text=format_history(selected))
    ctx = dict(
        base_context,
        history=format_history(selected),
        world="\n\n".join(c for _, c in lore_entries),
    )

    messages: list[dict] = []
    if blocks:
        messages.append({"role": "system", "content": "\n\n".join(blocks)})
    messages.extend(few_shot)
    messages.extend({"role": m.role, "content": m.content} for m in selected)
    messages.append(
        {"role": "user", "content": render_macros(user_input, variables, ctx)}
    )
    if character.post_history_instructions:
        phi = render_macros(
            character.post_history_instructions, variables, ctx
        ).strip()
        if phi:
            messages.append({"role": "system", "content": phi})
    return messages


def build_legacy(
    system_prompt: str,
    history: list[ChatMessage],
    user_input: str,
) -> list[dict]:
    messages: list[dict] = [{"role": "system", "content": system_prompt}]
    messages.extend(
        {"role": m.role, "content": m.content}
        for m in (history or [])
        if m.role in ("user", "assistant")
    )
    messages.append({"role": "user", "content": user_input})
    return messages

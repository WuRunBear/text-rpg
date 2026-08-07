from app.models.chat import ChatMessage
from app.models.session import Session

SUMMARY_SYSTEM_PROMPT = (
    "你是角色扮演对话的摘要助手。请把下面的旧摘要与新增对话合并成新的摘要。"
    "要求：以角色的视角用第三人称客观记录关键事实、人物关系、承诺与当前状态，"
    "保留对后续对话有用的信息，不添加新信息，语言简洁，不超过300字。"
    "只输出摘要正文。"
)

SUMMARY_MAX_TOKENS = 800


def should_summarize(messages: list[ChatMessage], threshold_tokens: int) -> bool:
    total = sum(len(m.content) // 4 for m in messages)
    return total >= threshold_tokens


def build_summary_messages(
    old_summary: str, chunk: list[ChatMessage]
) -> list[dict]:
    chunk_text = "\n".join(f"{m.role}: {m.content}" for m in chunk)
    user_text = f"旧摘要：\n{old_summary or '（无）'}\n\n新增对话：\n{chunk_text}"
    return [
        {"role": "system", "content": SUMMARY_SYSTEM_PROMPT},
        {"role": "user", "content": user_text},
    ]


async def summarize(
    old_summary: str, chunk: list[ChatMessage], llm_func
) -> str:
    messages = build_summary_messages(old_summary, chunk)
    return await llm_func(messages, max_tokens=SUMMARY_MAX_TOKENS)


async def roll(
    session: Session,
    llm_func,
    threshold_tokens: int,
    chunk_messages: int,
) -> bool:
    if len(session.messages) <= 2:
        return False
    if not should_summarize(session.messages, threshold_tokens):
        return False
    n = min(chunk_messages, len(session.messages) - 2)
    chunk = session.messages[:n]
    new_summary = await summarize(session.summary, chunk, llm_func)
    if not new_summary:
        return False
    session.summary = new_summary
    session.messages = session.messages[n:]
    return True

import asyncio

from app.models.chat import ChatMessage
from app.models.session import Session
from app.services import memory


def _messages(n, text="这是第"):
    return [
        ChatMessage(role="user" if i % 2 == 0 else "assistant", content=f"{text}{i}个字符x")
        for i in range(n)
    ]


def test_should_summarize():
    assert memory.should_summarize(_messages(40, text="字" * 1000), 3000) is True
    assert memory.should_summarize(_messages(1), 3000) is False


def test_build_summary_messages_includes_old_and_chunk():
    msgs = memory.build_summary_messages("旧摘要内容", [ChatMessage(role="user", content="新对话")])
    assert msgs[0]["role"] == "system"
    assert "旧摘要内容" in msgs[1]["content"]
    assert "user: 新对话" in msgs[1]["content"]


def test_roll_merges_and_pops_old_messages():
    called = []

    async def fake_llm(messages, **kw):
        called.append(messages)
        return "合并后的新摘要"

    session = Session(role_id="r", messages=_messages(30, text="字" * 1000))
    result = asyncio.run(memory.roll(session, fake_llm, threshold_tokens=3000, chunk_messages=10))
    assert result is True
    assert session.summary == "合并后的新摘要"
    assert len(session.messages) == 20
    assert len(called) == 1


def test_roll_skips_when_below_threshold():
    async def fake_llm(messages, **kw):
        return "摘要"

    session = Session(role_id="r", messages=_messages(3))
    result = asyncio.run(memory.roll(session, fake_llm, threshold_tokens=3000, chunk_messages=10))
    assert result is False
    assert session.summary == ""


def test_roll_keeps_at_least_two_messages():
    async def fake_llm(messages, **kw):
        return "摘要"

    session = Session(role_id="r", messages=_messages(6, text="字" * 1000))
    asyncio.run(memory.roll(session, fake_llm, threshold_tokens=3000, chunk_messages=10))
    assert len(session.messages) >= 2


def test_roll_empty_llm_reply_keeps_messages():
    async def fake_llm(messages, **kw):
        return ""

    session = Session(role_id="r", messages=_messages(6, text="字" * 1000))
    result = asyncio.run(memory.roll(session, fake_llm, threshold_tokens=3000, chunk_messages=10))
    assert result is False
    assert len(session.messages) == 6

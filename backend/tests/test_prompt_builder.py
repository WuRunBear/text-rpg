from app.models.chat import ChatMessage
from app.models.character import CharacterCard
from app.services import prompt_builder


def _make_card():
    return CharacterCard(
        id="test",
        name="测试角色",
        description="描述：{{char}}的{{user}}",
        personality="性格",
        scenario="场景",
        system_prompt="系统提示 {{var:未知变量}}",
        post_history_instructions="不要跳出角色，{{char}}记住我叫{{user}}",
        first_mes="你好，我是{{char}}",
        mes_example="",
    )


def _history(n=4, role="user", text="消息"):
    return [
        ChatMessage(role="user" if i % 2 == 0 else "assistant", content=f"{text}{i}")
        for i in range(n)
    ]


def test_macro_rendering():
    card = _make_card()
    msgs = prompt_builder.build_messages(
        character=card,
        persona_name="小明",
        persona="人设：程序员",
        memory="记忆：去过北京",
        lore_entries=[],
        variables={"未知变量": "值A"},
        history=_history(),
        user_input="用户输入",
        max_context_tokens=4096,
    )
    system = msgs[0]["content"]
    assert "描述：测试角色的小明" in system
    assert "系统提示 值A" in system
    assert "记忆：去过北京" in system
    assert msgs[-1]["content"] == "不要跳出角色，测试角色记住我叫小明"
    assert msgs[-1]["role"] == "system"


def test_unknown_macro_removed(caplog):
    card = _make_card()
    card.system_prompt = "带未知宏 {{不存在的宏}} 的内容"
    msgs = prompt_builder.build_messages(
        character=card,
        persona_name="",
        persona="",
        memory="",
        lore_entries=[],
        variables={},
        history=_history(),
        user_input="用户输入",
        max_context_tokens=4096,
    )
    assert "{{不存在的宏}}" not in msgs[0]["content"]
    assert any("未知宏" in r.message for r in caplog.records)


def test_assembly_order_and_few_shot():
    card = _make_card()
    card.mes_example = "{{user}}: 你好呀\n{{char}}: 欢迎光临"
    history = _history(2)
    msgs = prompt_builder.build_messages(
        character=card,
        persona_name="小明",
        persona="",
        memory="",
        lore_entries=[],
        variables={},
        history=history,
        user_input="最后一句",
        max_context_tokens=4096,
    )
    assert msgs[0]["role"] == "system"
    assert msgs[1] == {"role": "user", "content": "你好呀"}
    assert msgs[2] == {"role": "assistant", "content": "欢迎光临"}
    assert [m["role"] for m in msgs[3:5]] == ["user", "assistant"]
    assert msgs[5] == {"role": "user", "content": "最后一句"}
    assert msgs[-1]["role"] == "system"


def test_history_trim_by_budget():
    card = _make_card()
    long_msg = "字" * 1000
    history = _history(6, text=long_msg)
    msgs = prompt_builder.build_messages(
        character=card,
        persona_name="",
        persona="",
        memory="",
        lore_entries=[],
        variables={},
        history=history,
        user_input="hi",
        max_context_tokens=512,
    )
    kept = [m for m in msgs if m["role"] in ("user", "assistant") and m["content"] != "hi"]
    assert len(kept) < 6
    assert kept == [
        {"role": m.role, "content": m.content} for m in history[-len(kept):]
    ]


def test_history_macro():
    card = _make_card()
    card.system_prompt = "历史回顾：{{history}}"
    msgs = prompt_builder.build_messages(
        character=card,
        persona_name="",
        persona="",
        memory="",
        lore_entries=[],
        variables={},
        history=_history(2),
        user_input="hi",
        max_context_tokens=4096,
    )
    assert "user: 消息0" in msgs[0]["content"]
    assert "assistant: 消息1" in msgs[0]["content"]


def test_world_entries_positions():
    card = _make_card()
    lore_entries = [
        ("before_char", "前置世界信息"),
        ("after_char", "后置世界信息"),
    ]
    msgs = prompt_builder.build_messages(
        character=card,
        persona_name="",
        persona="",
        memory="MEM",
        lore_entries=lore_entries,
        variables={},
        history=_history(1),
        user_input="hi",
        max_context_tokens=4096,
    )
    system = msgs[0]["content"]
    assert system.index("前置世界信息") < system.index("MEM") < system.index("后置世界信息")


def test_build_legacy():
    history = _history(2)
    msgs = prompt_builder.build_legacy("你是系统", history, "输入")
    assert msgs[0] == {"role": "system", "content": "你是系统"}
    assert msgs[-1] == {"role": "user", "content": "输入"}

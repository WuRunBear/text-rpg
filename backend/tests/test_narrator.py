from app.models.chat import ChatMessage
from app.models.game_state import GameState
from app.models.npc import Npc
from app.models.story import NpcRole, Story
from app.services import narrator


def _story(mode="novel", viewpoint="protagonist"):
    return Story(
        id="s1",
        title="雾都迷案",
        mode=mode,
        viewpoint=viewpoint,
        genre="悬疑",
        world_setting="紫色大雾笼罩的城市",
        style="冷峻",
        opening="你站在雾都车站门口……",
        protagonist="侦探阿雾",
        system_prompt="",
        post_history_instructions="不要剧透结局",
        cast=[NpcRole(npc_id="n1", role="门卫", intro="守夜人")],
        lorebook_entry_ids=["l1"],
    )


def _history(n=4, text="消息"):
    return [
        ChatMessage(role="user" if i % 2 == 0 else "assistant", content=f"{text}{i}")
        for i in range(n)
    ]


def _npc_personas():
    return {
        "n1": Npc(
            id="n1", name="老陈", role="门卫", personality="沉默寡言，说话简短"
        )
    }


def test_novel_system_instruction():
    msgs = narrator.build_messages(
        story=_story("novel"),
        persona_name="小明",
        persona="",
        memory="",
        lore_entries=[],
        npc_personas=_npc_personas(),
        game_state=GameState(),
        history=[],
        user_input="向北走",
        continue_flag=False,
        max_context_tokens=4096,
    )
    system = msgs[0]["content"]
    assert "你是小说家，续写《雾都迷案》。" in system
    assert "题材：悬疑" in system
    assert "文风：冷峻" in system
    assert "第二人称" in system
    assert "老陈（门卫）：沉默寡言" in system
    assert msgs[-1]["role"] == "system"
    assert msgs[-1]["content"] == "不要剧透结局"


def test_rpg_system_instruction_and_state_block():
    state = GameState(
        variables={"生命": 80, "金币": 5},
        goals=[],
        current_location="车站广场",
        inventory=["手电筒"],
    )
    msgs = narrator.build_messages(
        story=_story("rpg"),
        persona_name="小明",
        persona="",
        memory="",
        lore_entries=[],
        npc_personas=_npc_personas(),
        game_state=state,
        history=[],
        user_input="查看背包",
        continue_flag=False,
        max_context_tokens=4096,
    )
    system = msgs[0]["content"]
    assert "你是文字冒险主持人，主持《雾都迷案》。" in system
    assert "主角：侦探阿雾" in system
    assert "位置：车站广场" in system
    assert "背包：手电筒" in system
    assert "生命：80" in system


def test_director_viewpoint():
    msgs = narrator.build_messages(
        story=_story("novel", "director"),
        persona_name="",
        persona="",
        memory="",
        lore_entries=[],
        npc_personas={},
        game_state=GameState(),
        history=[],
        user_input="安排一场雨夜追逐",
        continue_flag=False,
        max_context_tokens=4096,
    )
    assert "第三人称上帝视角" in msgs[0]["content"]


def test_continue_replaces_user_input():
    msgs = narrator.build_messages(
        story=_story("novel"),
        persona_name="",
        persona="",
        memory="",
        lore_entries=[],
        npc_personas={},
        game_state=GameState(),
        history=[],
        user_input="任意输入应被忽略",
        continue_flag=True,
        max_context_tokens=4096,
    )
    assert msgs[-2]["role"] == "user"
    assert msgs[-2]["content"] == narrator.CONTINUE_INSTRUCTION["novel"]


def test_rpg_continue_instruction():
    msgs = narrator.build_messages(
        story=_story("rpg"),
        persona_name="",
        persona="",
        memory="",
        lore_entries=[],
        npc_personas={},
        game_state=GameState(),
        history=[],
        user_input="x",
        continue_flag=True,
        max_context_tokens=4096,
    )
    assert msgs[-2]["content"] == narrator.CONTINUE_INSTRUCTION["rpg"]


def test_lore_entries_and_memory_in_system():
    msgs = narrator.build_messages(
        story=_story("novel"),
        persona_name="",
        persona="",
        memory="主角已抵达车站广场",
        lore_entries=[("before_char", "雾都禁入条例"), ("after_char", "月影会成员名单")],
        npc_personas={},
        game_state=GameState(),
        history=[],
        user_input="hi",
        continue_flag=False,
        max_context_tokens=4096,
    )
    system = msgs[0]["content"]
    assert "雾都禁入条例" in system
    assert "故事摘要：\n主角已抵达车站广场" in system


def test_history_trim_by_budget():
    long_msg = "字" * 1000
    history = _history(6, text=long_msg)
    msgs = narrator.build_messages(
        story=_story("novel"),
        persona_name="",
        persona="",
        memory="",
        lore_entries=[],
        npc_personas={},
        game_state=GameState(),
        history=history,
        user_input="hi",
        continue_flag=False,
        max_context_tokens=512,
    )
    kept = [m for m in msgs if m["role"] in ("user", "assistant") and m["content"] != "hi"]
    assert len(kept) < 6


def test_missing_cast_npc_skipped():
    msgs = narrator.build_messages(
        story=_story("novel"),
        persona_name="",
        persona="",
        memory="",
        lore_entries=[],
        npc_personas={},  # n1 缺失
        game_state=GameState(),
        history=[],
        user_input="hi",
        continue_flag=False,
        max_context_tokens=4096,
    )
    assert "老陈" not in msgs[0]["content"]


def test_persona_block_inserted():
    msgs = narrator.build_messages(
        story=_story("novel"),
        persona_name="小明",
        persona="孤僻的记者",
        memory="",
        lore_entries=[],
        npc_personas={},
        game_state=GameState(),
        history=[],
        user_input="hi",
        continue_flag=False,
        max_context_tokens=4096,
    )
    assert msgs[-3]["content"] == "【你的身份】小明：孤僻的记者"

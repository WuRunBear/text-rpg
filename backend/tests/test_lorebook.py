import pytest
from pydantic_settings import SettingsConfigDict

from app.config import Settings
from app.models.chat import ChatMessage
from app.models.lorebook import LorebookEntry
from app.services import lorebook


def _entry(**kw):
    defaults = dict(id="e1", name="条目", keys=["张雪峰"], content="张雪峰是考研名师", position="after_char")
    defaults.update(kw)
    return LorebookEntry(**defaults)


def test_constant_always_injected():
    e = _entry(constant=True, keys=[])
    assert lorebook.select_entries("随便聊聊", [], [e]) == [("after_char", e.content)]


def test_keyword_match_on_user_input_and_history():
    e = _entry(keys=["志愿填报"])
    assert lorebook.select_entries("帮我分析志愿填报", [], [e]) == [("after_char", e.content)]
    history = [ChatMessage(role="user", content="昨天聊了志愿填报的事")]
    assert lorebook.select_entries("继续", history, [e]) == [("after_char", e.content)]
    assert lorebook.select_entries("聊点别的", [], [e]) == []


def test_selective_only_matches_user_input():
    e = _entry(selective=True, keys=["考研"])
    history = [ChatMessage(role="user", content="考研该怎么准备")]
    assert lorebook.select_entries("换个话题", history, [e]) == []
    assert lorebook.select_entries("考研难吗", history, [e]) == [("after_char", e.content)]


def test_regex_key():
    e = _entry(keys=["/(\\d{4})年/"])
    assert lorebook.select_entries("2026年有什么机会", [], [e]) == [("after_char", e.content)]
    assert lorebook.select_entries("随便聊聊", [], [e]) == []


def test_disabled_skipped():
    e = _entry(enabled=False, keys=["张雪峰"])
    assert lorebook.select_entries("张雪峰是谁", [], [e]) == []


def test_sorting_by_insertion_order_then_priority():
    e1 = _entry(id="a", constant=True, content="A", insertion_order=2, priority=0)
    e2 = _entry(id="b", constant=True, content="B", insertion_order=1, priority=5)
    e3 = _entry(id="c", constant=True, content="C", insertion_order=1, priority=2)
    selected = lorebook.select_entries("x", [], [e1, e2, e3])
    assert [c for _, c in selected] == ["C", "B", "A"]


def test_recursive_expansion():
    parent = _entry(id="p", keys=["门派"], content="大门派包含隐藏信息", recursive=True)
    child = _entry(id="c", keys=["隐藏信息"], content="秘密地点")
    selected = lorebook.select_entries("加入门派", [], [parent, child])
    assert [c for _, c in selected] == ["大门派包含隐藏信息", "秘密地点"]


def test_storage_crud(tmp_path, monkeypatch):
    class TmpSettings(Settings):
        model_config = SettingsConfigDict(env_file=None, extra="ignore")

        data_dir: str = str(tmp_path)

    monkeypatch.setattr(lorebook, "get_settings", lambda: TmpSettings())

    e = lorebook.create(_entry(id=""))
    assert e.id
    assert lorebook.get(e.id) is not None
    e.content = "更新内容"
    lorebook.update(e)
    assert lorebook.get(e.id).content == "更新内容"
    assert lorebook.delete(e.id) is True
    assert lorebook.get(e.id) is None
    lorebook.create(_entry(id="dup"))
    with pytest.raises(ValueError):
        lorebook.create(_entry(id="dup"))

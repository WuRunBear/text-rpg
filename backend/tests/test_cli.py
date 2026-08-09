import io
import json

import pytest

from app import cli
from app.models.lorebook import LorebookEntry
from app.models.npc import Npc
from app.models.story import NpcRole, Story
from app.services import llm


def _cards():
    return [
        Npc(
            id="",
            name="张雪峰",
            description="考研名师",
            personality="东北大哥语气",
        ),
        Npc(
            id="",
            name="童锦程",
            description="情感导师",
            personality="说实话",
        ),
    ]


def _story():
    return Story(
        id="",
        title="雾都修仙传",
        mode="rpg",
        world_setting="神州大陆",
        cast=[NpcRole(npc_id="张雪峰", role="考研名师", intro="考研名师")],
        lorebook_entry_ids=["雾都"],
    )


def _entries():
    return [
        LorebookEntry(
            id="",
            name="雾都",
            keys=["雾都"],
            content="紫色大雾笼罩的城市",
        )
    ]


@pytest.fixture
def fake_stream(monkeypatch):
    async def _fake(prompt, name_hint="", exclude_names=None, exclude_lorebook_names=None, **kw):
        progress = kw.get("progress")
        if progress:
            progress({"event": "stage", "stage": "world", "message": "正在分析世界观、故事框架与角色名单…"})
            progress({"event": "attempt", "attempt": 1, "retries": 2})
            progress({"event": "result", "stage": "world", "ok": True, "attempts": 1, "names": 2})
            progress({"event": "stage", "stage": "character", "name": "张雪峰", "message": "正在提取角色「张雪峰」的完整设定…"})
            progress({"event": "attempt", "attempt": 1, "retries": 2})
            progress({"event": "result", "stage": "character", "name": "张雪峰", "ok": False, "attempts": 3, "error": "模型未返回内容"})
        yield "story", _story()
        yield "character", _cards()[0]
        yield "character", _cards()[1]
        yield "lorebook", _entries()[0]

    monkeypatch.setattr(cli.importer, "extract_stream", _fake)
    return _fake


def test_out_writes_review_files(tmp_path, fake_stream, capsys):
    out = tmp_path / "import"
    assert cli.main(["import-prompt", "--prompt", "设定全文", "--out", str(out)]) == 0
    files = list((out / "npcs").glob("*.json"))
    assert len(files) == 2
    assert len(list((out / "lorebook").glob("*.json"))) == 1
    for f in files:
        data = json.loads(f.read_text(encoding="utf-8"))
        assert data["id"].startswith("custom-")
        assert data["name"]
    story_files = list((out / "stories").glob("*.json"))
    assert len(story_files) == 1
    story_data = json.loads(story_files[0].read_text(encoding="utf-8"))
    assert story_data["title"] == "雾都修仙传"
    assert story_data["mode"] == "rpg"
    assert story_data["id"].startswith("story-")
    assert story_data["id"] == story_files[0].stem
    npc_ids = {
        json.loads(f.read_text(encoding="utf-8"))["name"]: json.loads(f.read_text(encoding="utf-8"))["id"]
        for f in files
    }
    entry_ids = {
        json.loads(f.read_text(encoding="utf-8"))["name"]: json.loads(f.read_text(encoding="utf-8"))["id"]
        for f in (out / "lorebook").glob("*.json")
    }
    assert story_data["cast"][0]["npc_id"] == npc_ids["张雪峰"]
    assert story_data["lorebook_entry_ids"] == [entry_ids["雾都"]]
    captured = capsys.readouterr().out
    assert "张雪峰" in captured
    assert "雾都" in captured
    assert "故事《雾都修仙传》" in captured
    assert "[进行] 正在分析世界观、故事框架与角色名单…" in captured
    assert "[OK]   世界观提取成功（尝试 1 次），识别 2 名角色" in captured
    assert "[FAIL] 角色「张雪峰」提取失败（尝试 3 次）：模型未返回内容" in captured
    assert "失败 1 个：张雪峰（尝试 3 次）" in captured


def test_commit_creates_in_store(tmp_path, fake_stream, monkeypatch, capsys):
    created_cards = []
    created_entries = []
    created_stories = []

    class FakeNpcStore:
        def list_npcs(self):
            return []

        def create(self, card):
            card.id = "custom-abc"
            created_cards.append(card)
            return card

    class FakeLorebook:
        def list_entries(self):
            return []

        def create(self, entry):
            entry.id = "e1"
            created_entries.append(entry)
            return entry

    class FakeStoryStore:
        def create(self, story):
            story.id = "s1"
            created_stories.append(story)
            return story

    monkeypatch.setattr(cli, "npc_store", FakeNpcStore())
    monkeypatch.setattr(cli, "lorebook", FakeLorebook())
    monkeypatch.setattr(cli, "story_store", FakeStoryStore())

    assert cli.main(["import-prompt", "--prompt", "x", "--commit"]) == 0
    assert len(created_cards) == 2
    assert created_cards[0].id == "custom-abc"
    assert len(created_entries) == 1
    assert len(created_stories) == 1
    story = created_stories[0]
    assert story.title == "雾都修仙传"
    assert story.cast[0].npc_id == "custom-abc"
    assert story.lorebook_entry_ids == ["e1"]
    captured = capsys.readouterr().out
    assert "张雪峰 (custom-abc)" in captured
    assert "雾都 (e1)" in captured


def test_commit_mode_override(tmp_path, fake_stream, monkeypatch, capsys):
    created_stories = []

    class FakeNpcStore:
        def list_npcs(self):
            return []

        def create(self, card):
            card.id = "custom-abc"
            return card

    class FakeLorebook:
        def list_entries(self):
            return []

        def create(self, entry):
            entry.id = "e1"
            return entry

    class FakeStoryStore:
        def create(self, story):
            created_stories.append(story)
            return story

    monkeypatch.setattr(cli, "npc_store", FakeNpcStore())
    monkeypatch.setattr(cli, "lorebook", FakeLorebook())
    monkeypatch.setattr(cli, "story_store", FakeStoryStore())

    assert cli.main(["import-prompt", "--prompt", "x", "--commit", "--mode", "novel"]) == 0
    assert created_stories[0].mode == "novel"


def test_out_resume_excludes_existing_names(tmp_path, monkeypatch):
    out = tmp_path / "import"
    char_dir = out / "npcs"
    char_dir.mkdir(parents=True)
    (char_dir / "custom-keep.json").write_text(
        json.dumps({"id": "custom-keep", "name": "张雪峰"}, ensure_ascii=False),
        encoding="utf-8",
    )
    lore_dir = out / "lorebook"
    lore_dir.mkdir(parents=True)
    (lore_dir / "e1.json").write_text(
        json.dumps({"id": "e1", "name": "雾都"}, ensure_ascii=False),
        encoding="utf-8",
    )
    captured_exclude = []
    captured_lore = []

    async def _fake(prompt, name_hint="", exclude_names=None, exclude_lorebook_names=None, **kw):
        captured_exclude.append(exclude_names)
        captured_lore.append(exclude_lorebook_names)
        yield "character", _cards()[1]

    monkeypatch.setattr(cli.importer, "extract_stream", _fake)

    assert cli.main(["import-prompt", "--prompt", "x", "--out", str(out)]) == 0
    assert captured_exclude == [["张雪峰"]]
    assert captured_lore == [["雾都"]]
    assert (out / "npcs" / "custom-keep.json").exists()
    assert len(list(char_dir.glob("*.json"))) == 2


def test_commit_resume_excludes_store_names(tmp_path, monkeypatch):
    captured_exclude = []
    captured_lore = []

    class FakeNpcStore:
        def list_npcs(self):
            return [Npc(id="a", name="张雪峰")]

        def create(self, card):
            card.id = "x"
            return card

    class FakeLorebook:
        def list_entries(self):
            return [LorebookEntry(id="e", name="雾都")]

        def create(self, entry):
            entry.id = "y"
            return entry

    async def _fake(prompt, name_hint="", exclude_names=None, exclude_lorebook_names=None, **kw):
        captured_exclude.append(exclude_names)
        captured_lore.append(exclude_lorebook_names)
        yield "character", _cards()[1]

    monkeypatch.setattr(cli, "npc_store", FakeNpcStore())
    monkeypatch.setattr(cli, "lorebook", FakeLorebook())
    monkeypatch.setattr(cli.importer, "extract_stream", _fake)

    assert cli.main(["import-prompt", "--prompt", "x", "--commit"]) == 0
    assert captured_exclude == [["张雪峰"]]
    assert captured_lore == [["雾都"]]


def test_partial_save_on_llm_error(tmp_path, monkeypatch):
    out = tmp_path / "import"
    yielded = []

    async def _fake(prompt, name_hint="", exclude_names=None, exclude_lorebook_names=None, **kw):
        yield "character", _cards()[0]
        raise llm.LLMError("连接超时")
    monkeypatch.setattr(cli.importer, "extract_stream", _fake)

    assert cli.main(["import-prompt", "--prompt", "x", "--out", str(out)]) == 1
    files = list((out / "npcs").glob("*.json"))
    assert len(files) == 1
    data = json.loads(files[0].read_text(encoding="utf-8"))
    assert data["name"] == "张雪峰"


def test_read_from_file(tmp_path, fake_stream, capsys):
    f = tmp_path / "prompt.txt"
    f.write_text("文件里的设定", encoding="utf-8")
    out = tmp_path / "o"
    cli.main(["import-prompt", "--file", str(f), "--out", str(out)])
    assert (out / "npcs").exists()


def test_read_from_stdin(fake_stream, monkeypatch, tmp_path, capsys):
    monkeypatch.setattr(cli.sys, "stdin", io.StringIO("管道输入设定"))
    out = tmp_path / "o"
    cli.main(["import-prompt", "--stdin", "--out", str(out)])
    assert (out / "npcs").exists()


def test_empty_prompt_exits(tmp_path):
    with pytest.raises(SystemExit):
        cli.main(["import-prompt", "--prompt", "   ", "--out", str(tmp_path)])


def test_missing_source_exits():
    with pytest.raises(SystemExit):
        cli.main(["import-prompt", "--out", "x"])


def test_limit_flags_passed_through(tmp_path, monkeypatch):
    captured = {}

    async def _fake(prompt, name_hint="", exclude_names=None, exclude_lorebook_names=None, **kw):
        captured.update({k: v for k, v in kw.items() if k != "progress"})
        yield "character", _cards()[0]

    monkeypatch.setattr(cli.importer, "extract_stream", _fake)
    out = tmp_path / "o"
    cli.main(
        ["import-prompt", "--prompt", "x", "--out", str(out),
         "--max-characters", "3", "--max-lore-entries", "5", "--retries", "6"]
    )
    assert captured == {"max_characters": 3, "max_lore_entries": 5, "retries": 6}


def test_retries_flag_default_none(tmp_path, monkeypatch):
    captured = {}

    async def _fake(prompt, name_hint="", exclude_names=None, exclude_lorebook_names=None, **kw):
        captured.update({k: v for k, v in kw.items() if k != "progress"})
        yield "character", _cards()[0]

    monkeypatch.setattr(cli.importer, "extract_stream", _fake)
    out = tmp_path / "o"
    cli.main(["import-prompt", "--prompt", "x", "--out", str(out)])
    assert captured["retries"] is None

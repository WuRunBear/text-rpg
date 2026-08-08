import io
import json

import pytest

from app import cli
from app.models.character import CharacterCard
from app.models.lorebook import LorebookEntry
from app.services import llm


def _cards():
    return [
        CharacterCard(
            id="",
            name="张雪峰",
            description="考研名师",
            personality="东北大哥语气",
        ),
        CharacterCard(
            id="",
            name="童锦程",
            description="情感导师",
            personality="说实话",
        ),
    ]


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
        yield "character", _cards()[0]
        yield "character", _cards()[1]
        yield "lorebook", _entries()[0]

    monkeypatch.setattr(cli.importer, "extract_stream", _fake)
    return _fake


def test_out_writes_review_files(tmp_path, fake_stream, capsys):
    out = tmp_path / "import"
    assert cli.main(["import-prompt", "--prompt", "设定全文", "--out", str(out)]) == 0
    files = list((out / "characters").glob("*.json"))
    assert len(files) == 2
    assert len(list((out / "lorebook").glob("*.json"))) == 1
    for f in files:
        data = json.loads(f.read_text(encoding="utf-8"))
        assert data["id"].startswith("custom-")
        assert data["name"]
    captured = capsys.readouterr().out
    assert "张雪峰" in captured
    assert "雾都" in captured


def test_commit_creates_in_store(tmp_path, fake_stream, monkeypatch, capsys):
    created_cards = []
    created_entries = []

    class FakeCharacterStore:
        def list_cards(self):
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

    monkeypatch.setattr(cli, "character_store", FakeCharacterStore())
    monkeypatch.setattr(cli, "lorebook", FakeLorebook())

    assert cli.main(["import-prompt", "--prompt", "x", "--commit"]) == 0
    assert len(created_cards) == 2
    assert created_cards[0].id == "custom-abc"
    assert len(created_entries) == 1
    captured = capsys.readouterr().out
    assert "张雪峰 (custom-abc)" in captured
    assert "雾都 (e1)" in captured


def test_out_resume_excludes_existing_names(tmp_path, monkeypatch):
    out = tmp_path / "import"
    char_dir = out / "characters"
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
    assert (out / "characters" / "custom-keep.json").exists()
    assert len(list(char_dir.glob("*.json"))) == 2


def test_commit_resume_excludes_store_names(tmp_path, monkeypatch):
    captured_exclude = []
    captured_lore = []

    class FakeCharacterStore:
        def list_cards(self):
            return [CharacterCard(id="a", name="张雪峰")]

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

    monkeypatch.setattr(cli, "character_store", FakeCharacterStore())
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
    files = list((out / "characters").glob("*.json"))
    assert len(files) == 1
    data = json.loads(files[0].read_text(encoding="utf-8"))
    assert data["name"] == "张雪峰"


def test_read_from_file(tmp_path, fake_stream, capsys):
    f = tmp_path / "prompt.txt"
    f.write_text("文件里的设定", encoding="utf-8")
    out = tmp_path / "o"
    cli.main(["import-prompt", "--file", str(f), "--out", str(out)])
    assert (out / "characters").exists()


def test_read_from_stdin(fake_stream, monkeypatch, tmp_path, capsys):
    monkeypatch.setattr(cli.sys, "stdin", io.StringIO("管道输入设定"))
    out = tmp_path / "o"
    cli.main(["import-prompt", "--stdin", "--out", str(out)])
    assert (out / "characters").exists()


def test_empty_prompt_exits(tmp_path):
    with pytest.raises(SystemExit):
        cli.main(["import-prompt", "--prompt", "   ", "--out", str(tmp_path)])


def test_missing_source_exits():
    with pytest.raises(SystemExit):
        cli.main(["import-prompt", "--out", "x"])


def test_limit_flags_passed_through(tmp_path, monkeypatch):
    captured = {}

    async def _fake(prompt, name_hint="", exclude_names=None, exclude_lorebook_names=None, **kw):
        captured.update(kw)
        yield "character", _cards()[0]

    monkeypatch.setattr(cli.importer, "extract_stream", _fake)
    out = tmp_path / "o"
    cli.main(
        ["import-prompt", "--prompt", "x", "--out", str(out),
         "--max-characters", "3", "--max-lore-entries", "5"]
    )
    assert captured == {"max_characters": 3, "max_lore_entries": 5}

import io
import json

import pytest

from app import cli
from app.models.character import CharacterCard
from app.models.lorebook import LorebookEntry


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
def fake_extract(monkeypatch):
    async def _fake(prompt, name_hint=""):
        return _cards(), _entries()

    monkeypatch.setattr(cli.importer, "extract", _fake)
    return _fake


def test_out_writes_review_files(tmp_path, fake_extract, capsys):
    out = tmp_path / "import"
    assert cli.main(["import-prompt", "--prompt", "设定全文", "--out", str(out)]) == 0
    char_dir = out / "characters"
    lore_dir = out / "lorebook"
    files = list(char_dir.glob("*.json"))
    assert len(files) == 2
    assert len(list(lore_dir.glob("*.json"))) == 1
    for f in files:
        data = json.loads(f.read_text(encoding="utf-8"))
        assert data["id"].startswith("custom-")
        assert data["name"]
    captured = capsys.readouterr().out
    assert "张雪峰" in captured
    assert "雾都" in captured


def test_commit_creates_in_store(tmp_path, fake_extract, monkeypatch, capsys):
    created_cards = []
    created_entries = []

    class FakeCharacterStore:
        def create(self, card):
            card.id = "custom-abc"
            created_cards.append(card)
            return card

    class FakeLorebook:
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


def test_read_from_file(tmp_path, fake_extract, capsys):
    f = tmp_path / "prompt.txt"
    f.write_text("文件里的设定", encoding="utf-8")
    out = tmp_path / "o"
    cli.main(["import-prompt", "--file", str(f), "--out", str(out)])
    assert (out / "characters").exists()


def test_read_from_stdin(fake_extract, monkeypatch, tmp_path, capsys):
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

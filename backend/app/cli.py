import argparse
import asyncio
import json
import sys
import uuid
from pathlib import Path

from app.config import get_settings
from app.models.character import CharacterCard
from app.models.lorebook import LorebookEntry
from app.services import character_store, importer, lorebook, llm


def _read_prompt(args: argparse.Namespace) -> str:
    if args.prompt:
        return args.prompt
    if args.file:
        path = Path(args.file)
        if not path.exists():
            raise SystemExit(f"文件不存在：{path}")
        return path.read_text(encoding="utf-8")
    if args.stdin:
        return sys.stdin.read()
    raise SystemExit("请用 --prompt / --file / --stdin 之一提供设定提示词")


def _write_review_files(
    out_dir: Path,
    characters: list[CharacterCard],
    entries: list[LorebookEntry],
) -> None:
    char_dir = out_dir / "characters"
    lore_dir = out_dir / "lorebook"
    char_dir.mkdir(parents=True, exist_ok=True)
    lore_dir.mkdir(parents=True, exist_ok=True)
    for card in characters:
        card.id = card.id or f"custom-{uuid.uuid4().hex[:8]}"
        (char_dir / f"{card.id}.json").write_text(
            json.dumps(card.model_dump(mode="json"), ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
    for entry in entries:
        entry.id = entry.id or uuid.uuid4().hex[:8]
        (lore_dir / f"{entry.id}.json").write_text(
            json.dumps(entry.model_dump(mode="json"), ensure_ascii=False, indent=2),
            encoding="utf-8",
        )


def _commit(
    characters: list[CharacterCard], entries: list[LorebookEntry]
) -> tuple[list[str], list[str]]:
    created_cards: list[str] = []
    created_entries: list[str] = []
    for card in characters:
        card = card.model_copy(deep=True)
        card.id = ""
        created = character_store.create(card)
        created_cards.append(f"{created.name} ({created.id})")
    for entry in entries:
        entry = entry.model_copy(deep=True)
        entry.id = ""
        created = lorebook.create(entry)
        created_entries.append(f"{created.name} ({created.id})")
    return created_cards, created_entries


async def _run(args: argparse.Namespace) -> int:
    prompt = _read_prompt(args)
    if not prompt.strip():
        raise SystemExit("设定提示词不能为空")

    try:
        characters, entries = await importer.extract(prompt, args.name)
    except llm.LLMError as e:
        raise SystemExit(f"LLM 调用失败：{e}")
    except ValueError as e:
        raise SystemExit(f"解析失败：{e}")

    if args.commit:
        cards, created_entries = _commit(characters, entries)
        print(f"已创建角色卡 {len(cards)} 张：")
        for c in cards:
            print(f"  - {c}")
        if created_entries:
            print(f"已创建世界书条目 {len(created_entries)} 条：")
            for e in created_entries:
                print(f"  - {e}")
        return 0

    out_dir = Path(args.out)
    _write_review_files(out_dir, characters, entries)
    print(f"解析结果已保存到：{out_dir.resolve()}")
    print(f"角色卡 {len(characters)} 张：")
    for card in characters:
        print(f"  - {card.name} ({card.id})")
    print(f"世界书 {len(entries)} 条：")
    for entry in entries:
        print(f"  - {entry.name} ({entry.id})")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="python -m app.cli",
        description="角色扮演引擎命令行工具",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p = sub.add_parser("import-prompt", help="从设定提示词提取角色卡与世界书")
    source = p.add_mutually_exclusive_group(required=True)
    source.add_argument("--prompt", help="直接传入设定提示词")
    source.add_argument("--file", help="从文件读取设定提示词")
    source.add_argument("--stdin", action="store_true", help="从标准输入读取")
    p.add_argument("--name", default="", help="角色名称提示（可选）")
    p.add_argument(
        "--out",
        default="app/data/import",
        help="输出文件夹（默认 app/data/import，相对于运行目录）",
    )
    p.add_argument(
        "--commit",
        action="store_true",
        help="直接写入 data/characters 与 data/lorebook 落库",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    return asyncio.run(_run(args))


if __name__ == "__main__":
    raise SystemExit(main())

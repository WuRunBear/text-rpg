import argparse
import asyncio
import json
import sys
import uuid
from pathlib import Path

from app.models.character import CharacterCard
from app.models.lorebook import LorebookEntry
from app.services import character_store, importer, llm, lorebook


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


def _existing_names_commit() -> tuple[list[str], list[str]]:
    return (
        [c.name for c in character_store.list_cards()],
        [e.name for e in lorebook.list_entries()],
    )


def _existing_names_out(out_dir: Path) -> tuple[list[str], list[str]]:
    char_dir = out_dir / "characters"
    names = []
    if char_dir.exists():
        for path in char_dir.glob("*.json"):
            try:
                data = json.loads(path.read_text(encoding="utf-8"))
                if data.get("name"):
                    names.append(data["name"])
            except (json.JSONDecodeError, ValueError):
                continue
    lore_dir = out_dir / "lorebook"
    lore_names = []
    if lore_dir.exists():
        for path in lore_dir.glob("*.json"):
            try:
                data = json.loads(path.read_text(encoding="utf-8"))
                if data.get("name"):
                    lore_names.append(data["name"])
            except (json.JSONDecodeError, ValueError):
                continue
    return names, lore_names


def _write_json(path: Path, data) -> None:
    path.write_text(
        json.dumps(data, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )


async def _run(args: argparse.Namespace) -> int:
    prompt = _read_prompt(args)
    if not prompt.strip():
        raise SystemExit("设定提示词不能为空")

    out_dir = None
    if args.commit:
        exclude, exclude_lore = _existing_names_commit()
    else:
        out_dir = Path(args.out)
        (out_dir / "characters").mkdir(parents=True, exist_ok=True)
        (out_dir / "lorebook").mkdir(parents=True, exist_ok=True)
        exclude, exclude_lore = _existing_names_out(out_dir)

    created_cards: list[str] = []
    created_entries: list[str] = []

    try:
        async for event, item in importer.extract_stream(
            prompt,
            args.name,
            exclude,
            exclude_lore,
            max_characters=args.max_characters,
            max_lore_entries=args.max_lore_entries,
        ):
            if event == "character":
                card: CharacterCard = item
                if args.commit:
                    card = card.model_copy(deep=True)
                    card.id = ""
                    created = character_store.create(card)
                    created_cards.append(f"{created.name} ({created.id})")
                else:
                    card = card.model_copy(deep=True)
                    card.id = card.id or f"custom-{uuid.uuid4().hex[:8]}"
                    _write_json(out_dir / "characters" / f"{card.id}.json", card.model_dump(mode="json"))
                    created_cards.append(f"{card.name} ({card.id})")
            else:
                entry: LorebookEntry = item
                if args.commit:
                    entry = entry.model_copy(deep=True)
                    entry.id = ""
                    created = lorebook.create(entry)
                    created_entries.append(f"{created.name} ({created.id})")
                else:
                    entry = entry.model_copy(deep=True)
                    entry.id = entry.id or uuid.uuid4().hex[:8]
                    _write_json(out_dir / "lorebook" / f"{entry.id}.json", entry.model_dump(mode="json"))
                    created_entries.append(f"{entry.name} ({entry.id})")
    except llm.LLMError as e:
        print(
            f"LLM 调用失败：{e}\n"
            f"已保存角色卡 {len(created_cards)} 张、世界书 {len(created_entries)} 条，"
            "重新运行本命令将从断点继续提取。",
            file=sys.stderr,
        )
        return 1
    except ValueError as e:
        print(f"解析失败：{e}", file=sys.stderr)
        return 1

    if args.commit:
        print(f"已创建角色卡 {len(created_cards)} 张：")
        for c in created_cards:
            print(f"  - {c}")
        if created_entries:
            print(f"已创建世界书条目 {len(created_entries)} 条：")
            for e in created_entries:
                print(f"  - {e}")
        return 0

    print(f"解析结果已保存到：{out_dir.resolve()}")
    print(f"角色卡 {len(created_cards)} 张：")
    for c in created_cards:
        print(f"  - {c}")
    print(f"世界书 {len(created_entries)} 条：")
    for e in created_entries:
        print(f"  - {e}")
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
    p.add_argument(
        "--max-characters",
        type=int,
        default=None,
        help="每次提取的角色数上限（默认取配置 IMPORT_MAX_CHARACTERS）",
    )
    p.add_argument(
        "--max-lore-entries",
        type=int,
        default=None,
        help="世界书条目数上限（默认取配置 IMPORT_MAX_LORE_ENTRIES）",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    return asyncio.run(_run(args))


if __name__ == "__main__":
    raise SystemExit(main())

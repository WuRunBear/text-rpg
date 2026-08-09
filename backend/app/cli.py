import argparse
import asyncio
import json
import logging
import sys
import uuid
from pathlib import Path

from app.models.lorebook import LorebookEntry
from app.models.npc import Npc
from app.models.story import NpcRole, Story
from app.services import importer, llm, lorebook, npc_store, story_store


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
        [c.name for c in npc_store.list_npcs()],
        [e.name for e in lorebook.list_entries()],
    )


def _existing_names_out(out_dir: Path) -> tuple[list[str], list[str]]:
    char_dir = out_dir / "npcs"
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


def _make_progress_printer() -> tuple[callable, dict[str, int]]:
    failures: dict[str, int] = {}

    def emit(event: dict) -> None:
        kind = event.get("event")
        if kind == "stage":
            print(f"[进行] {event.get('message', '')}", flush=True)
        elif kind == "attempt":
            print(
                f"\r       第 {event['attempt']}/{event['retries']} 次调用…",
                end="",
                flush=True,
            )
        elif kind == "result":
            if event.get("ok"):
                if event["stage"] == "world":
                    print(
                        f"\r[OK]   世界观提取成功（尝试 {event['attempts']} 次），"
                        f"识别 {event.get('names', 0)} 名角色",
                        flush=True,
                    )
                elif event["stage"] == "character":
                    print(
                        f"\r[OK]   角色「{event.get('name', '')}」提取成功"
                        f"（尝试 {event['attempts']} 次）",
                        flush=True,
                    )
                else:
                    print(
                        f"\r[OK]   世界书补充提取成功（尝试 {event['attempts']} 次，"
                        f"新增 {event.get('added', 0)} 条）",
                        flush=True,
                    )
            else:
                if event["stage"] == "world":
                    label = "世界观"
                elif event["stage"] == "character":
                    label = f"角色「{event.get('name', '')}」"
                else:
                    label = "世界书补充"
                print(
                    f"\r[FAIL] {label}提取失败（尝试 {event['attempts']} 次）："
                    f"{event.get('error', '')}",
                    flush=True,
                )
                if event["stage"] == "character":
                    failures[event.get("name", "")] = event["attempts"]

    return emit, failures


def _print_failure_summary(failures: dict[str, int]) -> None:
    if not failures:
        return
    detail = "、".join(
        f"{name}（尝试 {n} 次）" for name, n in failures.items()
    )
    print(f"失败 {len(failures)} 个：{detail}")


async def _run(args: argparse.Namespace) -> int:
    prompt = _read_prompt(args)
    if not prompt.strip():
        raise SystemExit("设定提示词不能为空")

    out_dir = None
    if args.commit:
        exclude, exclude_lore = _existing_names_commit()
    else:
        out_dir = Path(args.out)
        (out_dir / "npcs").mkdir(parents=True, exist_ok=True)
        (out_dir / "lorebook").mkdir(parents=True, exist_ok=True)
        exclude, exclude_lore = _existing_names_out(out_dir)

    story: Story | None = None
    created_cards: list[str] = []
    created_entries: list[str] = []
    npc_ids: dict[str, str] = {}
    lore_ids: dict[str, str] = {}

    progress, failures = _make_progress_printer()

    try:
        async for event, item in importer.extract_stream(
            prompt,
            args.name,
            exclude,
            exclude_lore,
            max_characters=args.max_characters,
            max_lore_entries=args.max_lore_entries,
            retries=args.retries,
            progress=progress,
        ):
            if event == "story":
                story = item
            elif event == "character":
                card: Npc = item
                if args.commit:
                    card = card.model_copy(deep=True)
                    card.id = ""
                    created = npc_store.create(card)
                    npc_ids[created.name] = created.id
                    created_cards.append(f"{created.name} ({created.id})")
                else:
                    card = card.model_copy(deep=True)
                    card.id = card.id or f"custom-{uuid.uuid4().hex[:8]}"
                    _write_json(out_dir / "npcs" / f"{card.id}.json", card.model_dump(mode="json"))
                    npc_ids[card.name] = card.id
                    created_cards.append(f"{card.name} ({card.id})")
            else:
                entry: LorebookEntry = item
                if args.commit:
                    entry = entry.model_copy(deep=True)
                    entry.id = ""
                    created = lorebook.create(entry)
                    lore_ids[created.name] = created.id
                    created_entries.append(f"{created.name} ({created.id})")
                else:
                    entry = entry.model_copy(deep=True)
                    entry.id = entry.id or uuid.uuid4().hex[:8]
                    _write_json(out_dir / "lorebook" / f"{entry.id}.json", entry.model_dump(mode="json"))
                    lore_ids[entry.name] = entry.id
                    created_entries.append(f"{entry.name} ({entry.id})")
    except llm.LLMError as e:
        print(
            f"LLM 调用失败：{e}\n"
            f"已保存 NPC {len(created_cards)} 个、世界书 {len(created_entries)} 条，"
            "重新运行本命令将从断点继续提取。",
            file=sys.stderr,
        )
        return 1
    except ValueError as e:
        print(
            f"解析失败：{e}\n"
            f"已保存 NPC {len(created_cards)} 个、世界书 {len(created_entries)} 条，"
            "重新运行本命令将从断点继续提取。",
            file=sys.stderr,
        )
        return 1

    if story is not None:
        if args.mode:
            story.mode = args.mode
        story.cast = [
            NpcRole(npc_id=npc_ids.get(c.npc_id, c.npc_id), role=c.role, intro=c.intro)
            for c in story.cast
        ]
        story.lorebook_entry_ids = [
            lore_ids.get(e, e) for e in story.lorebook_entry_ids
        ]
        if args.commit:
            story.id = ""
            story_store.create(story)
        else:
            story.id = story.id or f"story-{uuid.uuid4().hex[:8]}"
            (out_dir / "stories").mkdir(parents=True, exist_ok=True)
            _write_json(
                out_dir / "stories" / f"{story.id}.json",
                story.model_dump(mode="json"),
            )

    if args.commit:
        _print_failure_summary(failures)
        print(f"已创建故事《{story.title if story else '（无）'}》、NPC {len(created_cards)} 个：")
        for c in created_cards:
            print(f"  - {c}")
        if created_entries:
            print(f"已创建世界书条目 {len(created_entries)} 条：")
            for e in created_entries:
                print(f"  - {e}")
        return 0

    _print_failure_summary(failures)
    print(f"解析结果已保存到：{out_dir.resolve()}")
    if story is not None:
        print(
            f"故事《{story.title}》（{story.mode} / {story.viewpoint}），"
            f"已写入 stories/{story.id}.json"
        )
    print(f"NPC {len(created_cards)} 个：")
    for c in created_cards:
        print(f"  - {c}")
    print(f"世界书 {len(created_entries)} 条：")
    for e in created_entries:
        print(f"  - {e}")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="python -m app.cli",
        description="叙事引擎命令行工具",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p = sub.add_parser("import-prompt", help="从设定提示词提取故事、NPC 与世界书")
    source = p.add_mutually_exclusive_group(required=True)
    source.add_argument("--prompt", help="直接传入设定提示词")
    source.add_argument("--file", help="从文件读取设定提示词")
    source.add_argument("--stdin", action="store_true", help="从标准输入读取")
    p.add_argument("--name", default="", help="角色名称提示（可选）")
    p.add_argument(
        "--mode",
        choices=["novel", "rpg"],
        default=None,
        help="覆盖 AI 判断的故事模式（可选）",
    )
    p.add_argument(
        "--out",
        default="app/data/import",
        help="输出文件夹（默认 app/data/import，相对于运行目录）",
    )
    p.add_argument(
        "--commit",
        action="store_true",
        help="直接写入 data/npcs、data/lorebook 与 data/stories 落库",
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
    p.add_argument(
        "--retries",
        type=int,
        default=None,
        help="LLM 解析失败重试次数（默认 2）",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    logging.basicConfig(
        level=logging.INFO,
        format="%(levelname)s %(name)s: %(message)s",
    )
    args = build_parser().parse_args(argv)
    return asyncio.run(_run(args))


if __name__ == "__main__":
    raise SystemExit(main())

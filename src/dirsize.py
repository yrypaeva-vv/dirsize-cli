from __future__ import annotations

import argparse
import sys
from pathlib import Path

UNITS = ("B", "KiB", "MiB", "GiB", "TiB")


def human_size(size: int) -> str:
    value = float(size)
    for unit in UNITS:
        if value < 1024.0 or unit == UNITS[-1]:
            if unit == "B":
                return f"{int(value)} B"
            return f"{value:.1f} {unit}"
        value /= 1024.0
    return f"{size} B"


def directory_size(root: Path) -> int:
    total = 0
    pending = [root]
    while pending:
        current = pending.pop()
        try:
            entries = list(current.iterdir())
        except OSError:
            continue
        for entry in entries:
            try:
                if entry.is_symlink():
                    continue
                if entry.is_dir():
                    pending.append(entry)
                elif entry.is_file():
                    total += entry.stat().st_size
            except OSError:
                continue
    return total


def child_directory_sizes(root: Path) -> list[tuple[str, int]]:
    try:
        children = list(root.iterdir())
    except OSError as exc:
        raise OSError(f"cannot read {root}: {exc}") from exc
    rows: list[tuple[str, int]] = []
    for child in children:
        try:
            if child.is_symlink() or not child.is_dir():
                continue
        except OSError:
            continue
        rows.append((child.name, directory_size(child)))
    rows.sort(key=lambda item: (-item[1], item[0]))
    return rows


def format_row(name: str, size: int, human: bool) -> str:
    shown = human_size(size) if human else str(size)
    return f"{name}\t{shown}"


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="dirsize",
        description="Print total sizes of immediate child directories.",
    )
    parser.add_argument("path", nargs="?", default=".", help="directory to inspect")
    parser.add_argument(
        "--human",
        action="store_true",
        help="show sizes with binary units",
    )
    parser.add_argument(
        "--sort",
        choices=("size", "name"),
        default="size",
        help="sort rows by size descending or by name",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    root = Path(args.path)
    if not root.exists():
        print(f"dirsize: no such path: {root}", file=sys.stderr)
        return 2
    if not root.is_dir():
        print(f"dirsize: not a directory: {root}", file=sys.stderr)
        return 2
    try:
        rows = child_directory_sizes(root)
    except OSError as exc:
        print(f"dirsize: {exc}", file=sys.stderr)
        return 2
    if args.sort == "name":
        rows.sort(key=lambda item: item[0])
    for name, size in rows:
        print(format_row(name, size, args.human))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

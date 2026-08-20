from __future__ import annotations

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

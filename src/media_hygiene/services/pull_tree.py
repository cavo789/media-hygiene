"""Read the folders of `mh push`'s target: all of them, or one by its name."""

from __future__ import annotations

import os
from typing import TYPE_CHECKING

from media_hygiene.scan.skipped_dirs import SYSTEM_DIR_NAMES, matches_any

if TYPE_CHECKING:
    from collections.abc import Sequence
    from pathlib import Path


def held_folders(root: Path) -> list[str]:
    """The folders of the target, followed down while they hold one folder alone.

    Args:
        root: The target in the container.

    Returns:
        Their paths relative to it, below a drive letter.
    """
    held: list[str] = []
    for drive in _folders(root)[0]:
        if len(drive) != 1 or not drive.isalpha():
            continue
        folders, files = _folders(root / drive)
        if files:  # a whole drive pushed: `E:\` itself
            held.append(drive)
            continue
        for name in folders:
            below = f"{drive}/{name}"
            while True:
                inner, files = _folders(root / below)
                if files or len(inner) != 1:
                    break
                below = f"{below}/{inner[0]}"
            held.append(below)
    return held


def _folders(folder: Path) -> tuple[list[str], bool]:
    """Read one folder.

    Args:
        folder: The folder; missing or unreadable, it holds nothing.

    Returns:
        The names of its folders but the system ones, sorted; whether it holds a file.
    """
    names: list[str] = []
    files = False
    try:
        with os.scandir(folder) as entries:
            for entry in entries:
                if not entry.is_dir(follow_symlinks=False):
                    files = True
                elif not matches_any(entry.name, SYSTEM_DIR_NAMES):
                    names.append(entry.name)
    except OSError:
        return [], False
    return sorted(names), files


def found_folder(root: Path, parts: Sequence[str]) -> str | None:
    """Find a folder of the target whatever the case typed.

    Args:
        root: The target in the container.
        parts: The folders, the drive first.

    Returns:
        Its path as the target writes it; None when it is not there.
    """
    held: list[str] = []
    for part in parts:
        names = _folders(root.joinpath(*held))[0]
        match = next((n for n in names if n.casefold() == part.casefold()), None)
        if match is None:
            return None
        held.append(match)
    return "/".join(held) or None

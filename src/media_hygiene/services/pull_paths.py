"""Where a file of the target goes on the PC, and where its copy waits (0436)."""

from __future__ import annotations

from pathlib import PurePosixPath
from typing import TYPE_CHECKING

from media_hygiene.scan.skipped_dirs import PULL_STAGE

if TYPE_CHECKING:
    from collections.abc import Sequence
    from pathlib import Path

    from media_hygiene.services.pull_place import PullFolder


def stage_path(folder: PullFolder, path: str) -> str:
    """Where the copy of a path waits, relative to its folder's place.

    Args:
        folder: The folder.
        path: A path of the target, the folder itself or below it.

    Returns:
        `.mh-pull/2019/a.jpg`.
    """
    below = PurePosixPath(path).relative_to(folder.prefix)
    return str(PurePosixPath(PULL_STAGE) / below)


def folder_of(folders: Sequence[PullFolder], path: str) -> PullFolder:
    """The folder restored holding a file of the target.

    Args:
        folders: The folders restored.
        path: A path relative to the target, below one of them.

    Returns:
        It.
    """
    return next(one for one in folders if path.startswith(f"{one.prefix}/"))


def place_of(folders: Sequence[PullFolder], path: str) -> Path:
    """Where a file of the target goes on the PC.

    Args:
        folders: The folders to restore, one of them holding it.
        path: Its path relative to the target.

    Returns:
        Its container path.
    """
    folder = folder_of(folders, path)
    return folder.point / path.removeprefix(f"{folder.prefix}/")

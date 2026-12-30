"""What the target and the PC hold for `mh pull`, and what only moved on the PC (0436).

The folders restored and every photo folder mounted are listed once; a file missing at
its place but known elsewhere on the PC is `pull_moved`'s work.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING

from media_hygiene.paths.host_paths import is_within
from media_hygiene.paths.unc import UNC_FOLDER
from media_hygiene.scan.skipped_dirs import SYSTEM_DIR_NAMES, matches_any
from media_hygiene.services.pull_moved import find_moved, known_digests
from media_hygiene.services.pull_paths import place_of
from media_hygiene.services.pull_plan import PullSides
from media_hygiene.services.push_listing import list_tree
from media_hygiene.services.push_place import REMOVED_FOLDER

if TYPE_CHECKING:
    from collections.abc import Mapping, Sequence
    from pathlib import Path, PurePosixPath

    from media_hygiene.plan.push_entries import Stat
    from media_hygiene.services.pull_place import PullFolder
    from media_hygiene.services.push_place import Target
    from media_hygiene.services.runtime import Runtime


@dataclass(frozen=True, slots=True)
class PullListing:
    """Both sides, and how many entries could not be read on each."""

    sides: PullSides
    unread_target: int = 0
    unread_pc: int = 0


def list_pull(
    runtime: Runtime, target: Target, folders: Sequence[PullFolder]
) -> PullListing:
    """List the target's folders and the PC; find what moved.

    Args:
        runtime: Settings, mount points and output.
        target: The target of `mh push`, read-only.
        folders: The folders to restore.

    Returns:
        Both sides, keyed by the path relative to the target.
    """
    # The files deleted on purpose before a push: only counted, never back.
    aside = list_tree(target.point / REMOVED_FOLDER, REMOVED_FOLDER, _system)
    there: dict[str, Stat] = {}
    unread = 0
    for folder in folders:
        listed = list_tree(target.point / folder.prefix, folder.prefix, _system)
        there.update(listed.files)
        unread += len(listed.unreadable)
    library, unread_pc = _library(runtime, target, folders)
    pc = _at_places(there, folders, library)
    digests, present = find_moved(
        {
            (path, target.point / path, place_of(folders, path)): stat
            for path, stat in there.items()
            if path not in pc
        },
        library,
        known_digests(runtime),
    )
    sides = PullSides({**there, **aside.files}, pc, digests, present)
    return PullListing(sides, unread, unread_pc)


def _system(below: PurePosixPath) -> bool:
    """Skip the system folders, on both sides.

    Args:
        below: A folder.

    Returns:
        True for one of them.
    """
    return matches_any(below.name, SYSTEM_DIR_NAMES)


def _library(
    runtime: Runtime, target: Target, folders: Sequence[PullFolder]
) -> tuple[dict[Path, Stat], int]:
    """List every photo folder mounted, and the places restored.

    Args:
        runtime: Settings, mount points and output.
        target: The target, left out.
        folders: The folders to restore; one missing on the PC holds nothing.

    Returns:
        The files by container path, and how many entries could not be read.
    """
    data_dir = runtime.locations.data_dir
    backups = [runtime.mapper.to_container(b) for b in runtime.settings.folders.backups]
    out = (target.point, data_dir / UNC_FOLDER, *backups)
    roots = [folder.point for folder in folders]
    roots += [
        root
        for root in runtime.mounts.data_roots(data_dir)
        if root != data_dir and not any(is_within(root, other) for other in out)
    ]
    files: dict[Path, Stat] = {}
    unread = 0
    for root in roots:
        if any(root != other and is_within(root, other) for other in roots):
            continue  # listed with the folder holding it
        listed = list_tree(root, "", _system)
        files.update({root / p.lstrip("/"): stat for p, stat in listed.files.items()})
        unread += len(listed.unreadable)
    return files, unread


def _at_places(
    there: Mapping[str, Stat],
    folders: Sequence[PullFolder],
    library: Mapping[Path, Stat],
) -> dict[str, Stat]:
    """The PC's files at the places of the target's, compared without case.

    Args:
        there: The target's files.
        folders: The folders to restore.
        library: The PC's files.

    Returns:
        Those there, by the path as the target writes it.
    """
    folded = {str(path).casefold(): stat for path, stat in library.items()}
    found = {
        path: folded.get(str(place_of(folders, path)).casefold()) for path in there
    }
    return {path: stat for path, stat in found.items() if stat is not None}

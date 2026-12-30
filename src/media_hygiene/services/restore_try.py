r"""`mh pull --try`: does the backup really give the photos back? (0776).

`TRIED` photos drawn at random in the folder of `mh push`, copied by Windows into a
temporary folder (`mh_pull.ps1.j2`), then compared here: each copy must hold the bytes
(SHA-256) of the backup's file, read again, and those of the PC's own photo while that
one still has the same size and date. The backup and the photos are mounted read-only;
the temporary folder is Windows's, which removes it whatever happens. Only this check
writes the note the card reads: a run stopped before it leaves the last note as it was.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from pathlib import Path, PurePosixPath
from random import SystemRandom
from typing import TYPE_CHECKING, Final

from media_hygiene.constants import IMAGE_EXTENSIONS
from media_hygiene.errors import MountError
from media_hygiene.i18n import _
from media_hygiene.plan.push_entries import Entry, Stat
from media_hygiene.scan.hashing import full_digest
from media_hygiene.scan.skipped_dirs import SYSTEM_DIR_NAMES, matches_any
from media_hygiene.services.pull_lines import copy_line
from media_hygiene.services.pull_place import own_place
from media_hygiene.services.pull_tree import held_folders
from media_hygiene.services.push_listing import list_tree
from media_hygiene.services.push_place import host_join
from media_hygiene.services.restore_note import RestoreTry

if TYPE_CHECKING:
    from collections.abc import Sequence

    from media_hygiene.services.push_place import Target
    from media_hygiene.services.runtime import Runtime

# The photos of a try: enough to trust the way back, a few seconds to copy.
TRIED: Final = 20


@dataclass(frozen=True, slots=True)
class TryJob:
    """A restore tried: the backup it reads, the temporary folder it copies into."""

    runtime: Runtime
    target: Target
    into: str  # as Windows writes it


def draw(job: TryJob) -> list[str]:
    """Draw the photos to try.

    Args:
        job: The try.

    Returns:
        A `copy` line per photo, each into a numbered folder of its own.

    Raises:
        MountError: The target holds no photo.
    """
    found: list[Entry] = []
    for prefix in held_folders(job.target.point):
        listed = list_tree(job.target.point / prefix, prefix, _system)
        found += [
            Entry(path, stat)
            for path, stat in listed.files.items()
            if PurePosixPath(path).suffix.lower() in IMAGE_EXTENSIONS
        ]
    if not found:
        raise MountError(
            _("{target} holds no photo of mh push: nothing to try.").format(
                target=job.target.host
            )
        )
    drawn = SystemRandom().sample(found, min(TRIED, len(found)))
    return [
        copy_line(job.target, host_join(job.into, _numbered(number)), entry)
        for number, entry in enumerate(drawn, 1)
    ]


def compare(job: TryJob, drawn: Sequence[Entry]) -> tuple[RestoreTry, tuple[str, ...]]:
    """Compare the copies Windows made with the backup, and with the PC's photos.

    Args:
        job: The try.
        drawn: The photos, in the order they were drawn.

    Returns:
        The try, and the photos that did not come back, as the backup names them.
    """
    folder = job.runtime.mapper.to_container(job.into)
    bad = tuple(
        job.target.host_of(entry.path)
        for number, entry in enumerate(drawn, 1)
        if not _came_back(
            job, entry, folder / _numbered(number) / PurePosixPath(entry.path).name
        )
    )
    now = datetime.now().astimezone()
    good = len(drawn) - len(bad)
    return RestoreTry(now, job.target.host, len(drawn), good), bad


def _came_back(job: TryJob, entry: Entry, copy: Path) -> bool:
    """Tell whether one copy is the photo.

    Args:
        job: The try.
        entry: The photo, relative to the target.
        copy: Its copy in the temporary folder.

    Returns:
        False when it is missing, unreadable or of other bytes.
    """
    try:
        digest = full_digest(copy)
        if digest != full_digest(job.target.point / entry.path):
            return False
    except OSError:
        return False
    mine = job.runtime.mapper.to_container(own_place(entry.path))
    try:
        stat = mine.stat()
        if not Stat(stat.st_size, stat.st_mtime_ns).same(entry.stat):
            return True  # edited since the push: the backup keeps the version before
        return digest == full_digest(mine)
    except OSError:
        return True  # gone from the PC: the very case a backup is for


def _numbered(number: int) -> str:
    """The folder of a copy: two photos may have the same name.

    Args:
        number: The photo's, from 1.

    Returns:
        `01`.
    """
    return f"{number:02d}"


def _system(below: PurePosixPath) -> bool:
    """Skip the system folders.

    Args:
        below: A folder.

    Returns:
        True for one of them.
    """
    return matches_any(below.name, SYSTEM_DIR_NAMES)

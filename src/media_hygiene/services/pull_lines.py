r"""The orders of `mh pull` as lines, between the container and Windows (0436).

One line per order, its kind first, fields separated by a tab, host paths as Windows
writes them. The copies wait in `<folder>\.mh-pull` until each is proven, so an
interrupted copy never lies at a photo's place:

- `folder <C/Photos=C:\Photos> <C:\Photos>`: a folder to restore, and its place;
- `run <id>`, `threads <n>`;
- `copy <folder> <waiting folder> <name> <size> <mtime_ns> <path in the target>`;
- `place <waiting file> <folder> <file>`: proven, renamed, never over a file;
- `drop <waiting file>`: not what the target holds: erased.

`mh pull --try` (0776) uses `copy` alone, each file into a numbered temporary folder.
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import StrEnum
from pathlib import PurePosixPath
from typing import TYPE_CHECKING, Final

from media_hygiene.plan.push_entries import Entry, Stat
from media_hygiene.services.pull_paths import folder_of, stage_path
from media_hygiene.services.push_place import host_join

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator

    from media_hygiene.services.pull_place import PullFolder
    from media_hygiene.services.pull_run import PreparedPull
    from media_hygiene.services.push_place import Target

_TAB: Final = "\t"
_COPY_FIELDS: Final = 7
# The hidden command running the container's steps, for `mh` only.
PULL_STEP: Final = "pull-step"


class PullStep(StrEnum):
    """A step of `mh pull` run by the container."""

    FOLDERS = "folders"
    PLAN = "plan"
    START = "start"
    PROVE = "prove"
    DONE = "done"
    TRY = "try"
    TRIED = "tried"


class PullOrder(StrEnum):
    """The kind of a line."""

    FOLDER = "folder"
    RUN = "run"
    THREADS = "threads"
    COPY = "copy"
    PLACE = "place"
    DROP = "drop"


@dataclass(frozen=True, slots=True)
class ReadPull:
    """The plan's lines piped back: the run, and what it copies."""

    run_id: str
    copies: tuple[Entry, ...]


def folder_lines(folders: Iterable[PullFolder]) -> Iterator[str]:
    """Write the folders to restore: Windows checks their drives, then mounts them.

    Args:
        folders: Them.

    Yields:
        Each line, without its end.
    """
    for folder in folders:
        yield _line(PullOrder.FOLDER, folder.argument, folder.host)


def pull_lines(prepared: PreparedPull) -> Iterator[str]:
    """Write the plan as lines.

    Args:
        prepared: The plan of the run.

    Yields:
        Each line, without its end.
    """
    yield _line(PullOrder.RUN, prepared.run_id)
    yield _line(PullOrder.THREADS, str(prepared.threads))
    for path in prepared.plan.copies:
        folder = folder_of(prepared.folders, path)
        below = PurePosixPath(path)
        waiting = host_join(folder.host, stage_path(folder, str(below.parent)))
        yield copy_line(prepared.target, waiting, Entry(path, prepared.files[path]))


def copy_line(target: Target, waiting: str, entry: Entry) -> str:
    """Tell Windows to copy a file of the target into a waiting folder.

    Args:
        target: The target.
        waiting: The folder, as Windows writes it.
        entry: The file, relative to the target.

    Returns:
        The line.
    """
    path = PurePosixPath(entry.path)
    return _line(
        PullOrder.COPY,
        target.host_of(str(path.parent)),
        waiting,
        path.name,
        str(entry.stat.size),
        str(entry.stat.mtime_ns),
        entry.path,
    )


def placed_line(folder: PullFolder, path: str) -> str:
    """Tell Windows to give a proven copy its place.

    Args:
        folder: Its folder.
        path: The file, relative to the target.

    Returns:
        The line.
    """
    below = PurePosixPath(path).relative_to(folder.prefix)
    return _line(
        PullOrder.PLACE,
        host_join(folder.host, stage_path(folder, path)),
        host_join(folder.host, str(below.parent)),
        host_join(folder.host, str(below)),
    )


def drop_line(folder: PullFolder, path: str) -> str:
    """Tell Windows to erase a waiting copy that is not what the target holds.

    Args:
        folder: Its folder.
        path: The file, relative to the target.

    Returns:
        The line.
    """
    return _line(PullOrder.DROP, host_join(folder.host, stage_path(folder, path)))


def read_pull(lines: Iterable[str]) -> ReadPull:
    """Read the plan's lines piped back.

    Args:
        lines: Them, as `pull_lines` wrote them.

    Returns:
        The run and its copies; a line not understood is skipped.
    """
    run_id = ""
    copies: list[Entry] = []
    for line in lines:
        fields = line.rstrip("\r\n").split(_TAB)
        if fields[0] == PullOrder.RUN and len(fields) > 1:
            run_id = fields[1]
        elif fields[0] == PullOrder.COPY and len(fields) == _COPY_FIELDS:
            size, mtime_ns, path = fields[4:]
            copies.append(Entry(path, Stat(int(size), int(mtime_ns))))
    return ReadPull(run_id, tuple(copies))


def _line(order: PullOrder, *fields: str) -> str:
    """One line.

    Args:
        order: Its kind.
        *fields: Its fields.

    Returns:
        The kind and the fields, separated by tabs.
    """
    return _TAB.join((order.value, *fields))

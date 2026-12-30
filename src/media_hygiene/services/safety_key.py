"""What the slow facts of *Are my photos safe?* depend on, as one key (0692).

- the quarantines mounted (a drive's quarantine plugged in or out) and the runs in them
  (a `clean` adds one, a `purge` removes one);
- each run's journal: size, mtime and ctime, or missing (an `undo` appends to it; a
  journal put back by hand or restored from `mh backup` changes its ctime even when the
  copy keeps the mtime);
- without an index only (the count asks the disk then), each run's quarantine folders'
  stamps (a file removed by hand); walking them took 10 s of 11 via Docker (0819);
- the NAS listing the last proven push kept (`nas_cover`: a new push, one started or
  undone), and the backup folders, left out of the photos it lacks (0698);
- the index file (an audit: a kept twin or a file set aside removed by hand, seen then;
  until then the card may miscount it, but `purge` counts again, uncached, first).
"""

from __future__ import annotations

import hashlib
import json
import os
from dataclasses import dataclass
from pathlib import Path
from typing import TYPE_CHECKING

from media_hygiene.actions.journal import journal_file
from media_hygiene.actions.purge import run_folders
from media_hygiene.paths.mount_kind import MountKind
from media_hygiene.services.nas_cover_file import cover_file

if TYPE_CHECKING:
    from media_hygiene.services.runtime import Runtime

_Stamp = tuple[int, int, int] | None


@dataclass(frozen=True, slots=True)
class SlowAsk:
    """What the slow facts are read from."""

    runtime: Runtime
    runs: tuple[str, ...]
    folders: tuple[Path, ...]  # the quarantines mounted


def index_of(runtime: Runtime) -> Path | None:
    """The index, when `/cache` is kept.

    Args:
        runtime: Mount points.

    Returns:
        It, or None.
    """
    return runtime.locations.index_file if runtime.persistent(MountKind.CACHE) else None


def safety_key(ask: SlowAsk) -> str:
    """The digest of everything the slow facts depend on.

    Args:
        ask: The runtime, the runs, the quarantines.

    Returns:
        A hexadecimal SHA-256.
    """
    locations = ask.runtime.locations
    parts: list[object] = [[str(folder) for folder in ask.folders]]
    walk = index_of(ask.runtime) is None or not locations.index_file.is_file()
    for run in ask.runs:
        parts.append([run, _stamp(journal_file(locations.journal_dir, run))])
        if walk:  # the count asks the disk: its folders say what changed
            parts.append([_tree(here) for here in run_folders(ask.folders, run)])
    parts.append(_stamp(locations.index_file))
    parts.append(_stamp(cover_file(locations.cache_dir)))
    parts.append([str(folder) for folder in backup_points(ask.runtime)])
    return hashlib.sha256(json.dumps(parts).encode()).hexdigest()


def _tree(folder: Path) -> list[list[object]]:
    """Every folder below a run's quarantine folder, with its stamp.

    Args:
        folder: The run's folder in one quarantine.

    Returns:
        [path, stamp] per folder, sorted.
    """
    return sorted(
        [str(here), _stamp(Path(here))] for here, _dirs, _files in os.walk(folder)
    )


def _stamp(path: Path) -> _Stamp:
    """Size, mtime and ctime of a file or folder, None when it is missing.

    Args:
        path: The file or folder.

    Returns:
        The stamp.
    """
    try:
        found = path.stat()
    except OSError:
        return None
    return (found.st_size, found.st_mtime_ns, found.st_ctime_ns)


def backup_points(runtime: Runtime) -> tuple[Path, ...]:
    """The backup folders, compared and never pushed, in the container.

    Args:
        runtime: Settings and mount points.

    Returns:
        Them.
    """
    backups = runtime.settings.folders.backups
    return tuple(runtime.mapper.to_container(folder) for folder in backups)

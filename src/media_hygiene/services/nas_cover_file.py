"""Keep and read the listing of the push target in `/cache` (0698): see `nas_cover`."""

from __future__ import annotations

import contextlib
import json
from datetime import datetime
from functools import lru_cache
from typing import TYPE_CHECKING, Final

from media_hygiene.plan.push_entries import Stat
from media_hygiene.services.nas_cover import Held, NasCover

if TYPE_CHECKING:
    from pathlib import Path

COVER_NAME: Final = "nas-cover.json"
# The listing taken out of use: only its digests are read again, for the next one.
_FORMER_NAME: Final = "nas-cover.former.json"


def cover_file(cache_dir: Path) -> Path:
    """Where the listing is kept.

    Args:
        cache_dir: Cache mount point.

    Returns:
        `/cache/nas-cover.json`.
    """
    return cache_dir / COVER_NAME


def keep_cover(cache_dir: Path, cover: NasCover) -> None:
    """Replace the kept listing, atomically; a write refused leaves none.

    Args:
        cache_dir: Cache mount point.
        cover: What the push found.
    """
    file = cover_file(cache_dir)
    said = {
        "run_id": cover.run_id,
        "target": cover.target,
        "made": cover.made.isoformat() if cover.made else None,
        "files": {
            path.casefold(): [held.stat.size, held.stat.mtime_ns, held.ends]
            for path, held in sorted(cover.files.items())
        },
    }
    temporary = file.with_name(f".{file.name}.tmp")
    try:
        temporary.write_text(json.dumps(said), "utf-8")
        temporary.replace(file)
    except OSError:
        with contextlib.suppress(OSError):
            file.unlink(missing_ok=True)  # an old listing must not outlive this push
    else:
        with contextlib.suppress(OSError):
            file.with_name(_FORMER_NAME).unlink(missing_ok=True)


def forget_cover(cache_dir: Path) -> None:
    """Take the listing out of use: the target is about to change, or did.

    Args:
        cache_dir: Cache mount point.

    Raises:
        OSError: It is still there: the caller must not go on.
    """
    file = cover_file(cache_dir)
    with contextlib.suppress(FileNotFoundError):
        file.replace(file.with_name(_FORMER_NAME))


def read_cover(cache_dir: Path) -> NasCover:
    """The listing kept, decoded once per version of the file.

    Args:
        cache_dir: Cache mount point.

    Returns:
        It; empty when no push was proven or the file does not load.
    """
    return _read(cover_file(cache_dir))


def former_cover(cache_dir: Path) -> NasCover:
    """The listing in use, else the one just taken out of use: its digests only.

    Args:
        cache_dir: Cache mount point.

    Returns:
        It; never a claim on what the target holds now.
    """
    cover = read_cover(cache_dir)
    return cover if cover.made else _read(cache_dir / _FORMER_NAME)


def _read(file: Path) -> NasCover:
    """Read a listing.

    Args:
        file: Its file.

    Returns:
        It; empty when it is missing or does not load.
    """
    try:
        stat = file.stat()
    except OSError:
        return NasCover()
    return _decoded(file, (stat.st_ino, stat.st_size, stat.st_mtime_ns))


@lru_cache(maxsize=4)
def _decoded(file: Path, identity: tuple[int, int, int]) -> NasCover:
    """Decode the listing once per identity.

    Args:
        file: The listing.
        identity: Its inode, size and modification time (the cache key).

    Returns:
        It; empty when it does not load.
    """
    del identity  # the key only
    try:
        kept = json.loads(file.read_text("utf-8"))
        files = {
            str(path): Held(Stat(int(size), int(mtime)), str(ends) if ends else None)
            for path, (size, mtime, ends) in kept["files"].items()
        }
        made = datetime.fromisoformat(kept["made"])
        return NasCover(str(kept["run_id"]), str(kept["target"]), made, files)
    except OSError, ValueError, KeyError, TypeError, AttributeError:
        return NasCover()

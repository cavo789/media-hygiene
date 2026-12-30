"""The listing a proven push keeps of its target, written from files at hand (0698)."""

from __future__ import annotations

from datetime import datetime
from typing import TYPE_CHECKING, Final

from media_hygiene.plan.push_entries import Stat
from media_hygiene.scan.hashing import partial_digest
from media_hygiene.services.nas_cover import Held, NasCover
from media_hygiene.services.nas_cover_file import keep_cover

if TYPE_CHECKING:
    from collections.abc import Iterable
    from pathlib import Path

NAS: Final = "\\\\nas\\photos"
RUN: Final = "20261113-090000"


def held(file: Path) -> Held:
    """What a push that copied this file as it is now reads back."""
    stat = file.stat()
    return Held(Stat(stat.st_size, stat.st_mtime_ns), partial_digest(file))


def listed(cache_dir: Path, files: Iterable[Path], target: str = NAS) -> NasCover:
    """Keep the listing a proven push of these files would keep."""
    found = {str(file): held(file) for file in files}
    cover = NasCover(RUN, target, datetime.now().astimezone(), found)
    cache_dir.mkdir(parents=True, exist_ok=True)
    keep_cover(cache_dir, cover)
    return cover

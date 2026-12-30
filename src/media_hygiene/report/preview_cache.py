"""Previews kept in the cache folder: each photo is decoded once per size.

A preview is named after the file's path, size and modification time, its size in
pixels and the way previews are made (`_VERSION`): a file changed since gets a new
one. Written under a temporary name, then renamed, so a crash never leaves half a
JPEG. A picture that cannot be decoded is kept as an empty file for a day: a read that
failed for a moment (a share busy, a file still being copied) raises what a damaged
picture raises, so the marker is not trusted for good, nor in its first seconds (the
page's second try, 0313). A cache folder that cannot be
written only means the preview is rendered again next time. Without a persistent
`/cache`, nothing is kept.
"""

from __future__ import annotations

import contextlib
import hashlib
import os
import time
from dataclasses import dataclass
from functools import partial
from typing import TYPE_CHECKING, Final

from media_hygiene.constants import MediaKind
from media_hygiene.report.thumbnails import jpeg_preview
from media_hygiene.scan.degree_tags import degree_tagged
from media_hygiene.scan.filters import media_kind

if TYPE_CHECKING:
    from collections.abc import Callable
    from concurrent.futures import Executor
    from pathlib import Path

# Raise it when previews are made differently: every preview is then made again.
_VERSION: Final = 1
# Videos got a frame in 0373: their empty previews of before (no picture) are not read.
_VIDEO_VERSION: Final = 2
# A tag in degrees (`90`, `180`) is applied since 0724: only those previews are remade.
_DEGREES_VERSION: Final = "1d"
_NAME_LENGTH: Final = 32
_SUFFIX: Final = ".jpg"
_PARTIAL: Final = ".part"
# An empty preview (no picture) is believed this long, then the picture is tried again.
FAILED_RETRY_S: Final = 24 * 3600
# But not at once: a page asks a failed picture again after a moment (0313).
FAILED_DOUBT_S: Final = 10.0


@dataclass(frozen=True, slots=True)
class PreviewJob:
    """One preview: the picture, its longer side, the folder previews are kept in."""

    source: Path
    edge: int
    folder: Path | None


@dataclass(frozen=True, slots=True)
class PreviewPool:
    """Where previews are rendered (the worker pool) and kept (None: nowhere)."""

    executor: Executor
    folder: Path | None = None

    def renderer(self, edge: int) -> Callable[[Path], bytes | None]:
        """A function rendering one picture at this size, for the pool.

        Args:
            edge: The longer side, in pixels.

        Returns:
            It, picklable: it runs in a worker process.
        """
        return partial(render_kept, edge, self.folder)


def render_kept(edge: int, folder: Path | None, source: Path) -> bytes | None:
    """Render a picture at a size, through the cache.

    Args:
        edge: The longer side, in pixels.
        folder: The cache folder, or None.
        source: Image or RAW file.

    Returns:
        The JPEG bytes, or None when the picture cannot be decoded.
    """
    return cached_preview(PreviewJob(source, edge, folder), doubting=True)


def cached_preview(job: PreviewJob, *, doubting: bool = False) -> bytes | None:
    """Read the preview from the cache, or render it and keep it there.

    Runs in a worker process.

    Args:
        job: The picture, the size and the cache folder.
        doubting: Try again a picture that failed a moment ago (a served page).

    Returns:
        The JPEG bytes, or None when the picture cannot be decoded.
    """
    if job.folder is None:
        return jpeg_preview(job.source, job.edge)
    try:
        version = job.source.stat()
    except OSError:
        return None
    target = job.folder / preview_key(job, version.st_size, version.st_mtime_ns)
    with contextlib.suppress(OSError):
        kept = target.read_bytes()
        if kept:
            os.utime(target)  # used now: trimmed last
            return kept
        age = time.time() - target.stat().st_mtime
        if doubting and age < FAILED_DOUBT_S:  # once more; the marker keeps its time
            return _rendered(job, target, again=True)
        if age < FAILED_RETRY_S:
            return None  # empty: this version could not be shown lately
    return _rendered(job, target)


def _rendered(job: PreviewJob, target: Path, *, again: bool = False) -> bytes | None:
    """Render a preview, and keep it, or keep the marker of a failure.

    Args:
        job: The picture, the size and the cache folder.
        target: Where it is kept.
        again: It failed a moment ago: its marker keeps its time.

    Returns:
        The JPEG bytes, or None when the picture cannot be decoded.
    """
    image = jpeg_preview(job.source, job.edge)
    # Unplugged meanwhile: no failure to remember.
    if image or (not again and job.source.exists()):
        keep_preview(target, image or b"")
    return image


def kept_preview(job: PreviewJob, size: int, mtime_ns: int) -> bytes | None:
    """The preview already kept of a version of a file, the file itself not read.

    For a file out of reach: its disk not plugged in, its NAS asleep (0787, 0789).

    Args:
        job: The picture, the size and the cache folder.
        size: The file's size, as the index knows it.
        mtime_ns: Its modification time, as the index knows it.

    Returns:
        The JPEG bytes, or None when none was kept.
    """
    if job.folder is None:
        return None
    try:
        return (job.folder / preview_key(job, size, mtime_ns)).read_bytes() or None
    except OSError:
        return None


def preview_key(job: PreviewJob, size: int, mtime_ns: int) -> str:
    """Name the preview of one version of a file at one size.

    Args:
        job: The picture and the size.
        size: The file's size, in bytes.
        mtime_ns: Its modification time.

    Returns:
        A file name such as `0f3a….jpg`.
    """
    version: int | str = _VERSION
    if media_kind(job.source) is MediaKind.VIDEO:
        version = _VIDEO_VERSION
    elif degree_tagged(job.source):
        version = _DEGREES_VERSION
    key = f"{version}\0{job.source}\0{size}\0{mtime_ns}\0{job.edge}"
    return hashlib.sha256(key.encode()).hexdigest()[:_NAME_LENGTH] + _SUFFIX


def keep_preview(target: Path, image: bytes) -> None:
    """Write a preview whole, or not at all.

    Args:
        target: Its place in the cache.
        image: The JPEG bytes; empty when the picture cannot be shown.
    """
    partial_file = target.with_name(f"{target.name}.{os.getpid()}{_PARTIAL}")
    with contextlib.suppress(OSError):
        target.parent.mkdir(parents=True, exist_ok=True)
        partial_file.write_bytes(image)
        partial_file.replace(target)

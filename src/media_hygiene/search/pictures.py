"""The pictures of the search page: small and large previews, and the originals."""

from __future__ import annotations

import asyncio
from dataclasses import dataclass
from functools import partial
from http import HTTPStatus
from typing import TYPE_CHECKING

from media_hygiene.report.preview_cache import PreviewJob, PreviewPool, kept_preview
from media_hygiene.report.thumbnails import REVIEW_EDGE
from media_hygiene.review.away import away_tile
from media_hygiene.review.http import ContentType, Response
from media_hygiene.review.originals import original_response
from media_hygiene.review.preview_failure import say_not_shown
from media_hygiene.review.reach import away_from, in_time
from media_hygiene.review.respond import IMMUTABLE_S
from media_hygiene.review.slow_log import Laps, timed_call
from media_hygiene.review.versioned import kept_for_good
from media_hygiene.search.stable_pictures import (
    parsed_name,
    picture_tag,
    still_this_version,
)
from media_hygiene.search.thumbs import GRID_EDGE
from media_hygiene.search.views import (
    JPEG,
    ORIGINAL_PREFIX,
    PREVIEW_PREFIX,
    THUMB_PREFIX,
)

if TYPE_CHECKING:
    from concurrent.futures import Executor
    from pathlib import Path

    from media_hygiene.index.descriptions import PhotoVersion
    from media_hygiene.search.picture_sources import Sources
    from media_hygiene.services.whereabouts import AwayFolder


@dataclass(frozen=True, slots=True)
class Pictures:
    """Renders the previews in the worker pool, kept in the cache folder."""

    index: Sources  # the page's index, or the library's own lookups
    previews: Path | None  # the cache folder of previews, if any
    executor: Executor

    async def answer(self, path: str) -> Response | None:
        """Serve a preview or an original.

        Args:
            path: The path asked for.

        Returns:
            The response (404 for an unknown key or a file that cannot be shown),
            or None when the path names no picture.
        """
        if path.startswith(ORIGINAL_PREFIX):
            return await original_response(path, self.source)
        for prefix in (THUMB_PREFIX, PREVIEW_PREFIX):
            if path.startswith(prefix) and path.endswith(JPEG):
                return await self._picture(prefix, path)
        return None

    async def _picture(self, prefix: str, path: str) -> Response:
        """Render a small or a large preview in the worker pool.

        A name with the file's version (`12.<tag>`) is kept by the browser for good
        while the file is still that version; an older version's: 404.

        Args:
            prefix: `/thumb/` or `/preview/`.
            path: The path asked for.

        Returns:
            The JPEG, or 404.
        """
        named = parsed_name(path.removeprefix(prefix).removesuffix(JPEG))
        photo = None if named is None else self.index.source_of(named[0])
        if named is None or photo is None:
            return Response(HTTPStatus.NOT_FOUND)
        edge = REVIEW_EDGE if prefix == PREVIEW_PREFIX else GRID_EDGE
        tag = named[1]
        if tag and tag != picture_tag(photo, edge):
            return Response(
                HTTPStatus.NOT_FOUND
            )  # another version: the page lists again
        if (folder := await away_from(photo.path)) is not None:  # 0787, 0789
            return await self._out_of_reach(photo, edge, folder)
        image = await self._rendered(photo.path, edge, f"{prefix}{named[0]}")
        if image is None:
            return Response(HTTPStatus.NOT_FOUND)
        same = bool(tag) and await asyncio.to_thread(still_this_version, photo)
        if same or await asyncio.to_thread(kept_for_good, photo.path):  # `?v=` (0701)
            return Response(HTTPStatus.OK, image, ContentType.JPEG, max_age=IMMUTABLE_S)
        return Response(HTTPStatus.OK, image, ContentType.JPEG, cacheable=True)

    async def _rendered(self, photo: Path, edge: int, name: str) -> bytes | None:
        """Render a picture in the worker pool.

        Args:
            photo: The file, in the container.
            edge: The picture's longer side.
            name: What the log of slow pictures calls it.

        Returns:
            The JPEG; None when it cannot be shown, or its NAS fell asleep meanwhile.
        """
        render = PreviewPool(self.executor, self.previews).renderer(edge)
        loop, laps = asyncio.get_running_loop(), Laps(name)
        call = partial(timed_call, render, photo)
        reading = partial(loop.run_in_executor, self.executor, call)
        try:
            image, worked = await in_time(photo, reading)
        except TimeoutError:
            return None
        laps.steps += [("queue", laps.since() - worked), ("render", worked)]
        laps.said()
        if image is None:
            await say_not_shown(photo)
        return image

    async def _out_of_reach(
        self, photo: PhotoVersion, edge: int, folder: AwayFolder
    ) -> Response:
        """The preview kept of a file that cannot be read now, else a drawing.

        Args:
            photo: The file and its version, as the index knows it.
            edge: The picture's longer side.
            folder: Its folder, not plugged in or silent.

        Returns:
            The picture, never kept by the browser: the folder may come back.
        """
        job = PreviewJob(photo.path, edge, self.previews)
        image = await asyncio.to_thread(kept_preview, job, photo.size, photo.mtime_ns)
        if image is None:
            return away_tile(folder)
        return Response(HTTPStatus.OK, image, ContentType.JPEG)

    def source(self, key: str) -> Path | None:
        """The file a key names: an original, a video.

        Args:
            key: The key, from the page.

        Returns:
            The file, in the container, or None for an unknown key.
        """
        photo = self.index.source_of(int(key)) if key.isdigit() else None
        return None if photo is None else photo.path

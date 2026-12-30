"""The pictures of the show: the phone's thumbnails, the TV's pictures. Its files only.

`/thumb/<key>.jpg` is the grid's thumbnail of `library` (kept in the cache folder);
`/tv/<key>.jpg` the TV's picture (`screen_jpeg`); `/film/<key>.<ext>` a video, as it
is (`films`). Only the keys of the show are answered: a phone or a TV never reaches
another file of the library, nor the original of a photo.
"""

from __future__ import annotations

from dataclasses import dataclass
from http import HTTPStatus
from typing import TYPE_CHECKING, Final

from media_hygiene.review.http import Response
from media_hygiene.review.local_app import jpeg_response
from media_hygiene.review.reach import away_from
from media_hygiene.review.versioned import tagged
from media_hygiene.search.views import JPEG, THUMB_PREFIX
from media_hygiene.slideshow.films import FILM_PREFIX, film_path, film_response

if TYPE_CHECKING:
    from concurrent.futures import Executor
    from pathlib import Path

    from media_hygiene.review.http import Request
    from media_hygiene.search.pictures import Pictures
    from media_hygiene.slideshow.desk import Desk
    from media_hygiene.slideshow.screen_jpeg import ScreenJob
    from media_hygiene.slideshow.slides import Slide

TV_PREFIX: Final = "/tv/"


def tv_path(key: int, tag: str = "") -> str:
    """The address of a photo's TV picture.

    Args:
        key: The photo's key.
        tag: Its file's version (`Slide.tag`): kept by the browser for good (0723).

    Returns:
        E.g. `/tv/12.jpg?v=0f3a…`.
    """
    return tagged(f"{TV_PREFIX}{key}{JPEG}", tag)


def relative(path: str) -> str:
    """An address of the show, relative to its page: under `/slideshow/` too (0417).

    Args:
        path: E.g. `/tv/12.jpg`.

    Returns:
        E.g. `tv/12.jpg`.
    """
    return path.lstrip("/")


def thumb_path(key: int, tag: str = "") -> str:
    """The address of a photo's thumbnail.

    Args:
        key: The photo's key.
        tag: Its file's version (`Slide.tag`): kept by the browser for good (0723).

    Returns:
        E.g. `/thumb/12.jpg?v=0f3a…`.
    """
    return tagged(f"{THUMB_PREFIX}{key}{JPEG}", tag)


def picture_paths(slide: Slide) -> dict[str, object]:
    """A file's key, thumbnail and picture addresses, with its version (0723).

    A video's thumbnail is one of its frames, decoded once and kept in the cache
    (`report.video_preview`); it has no picture: it plays as it is (0733).

    Args:
        slide: The photo or the video.

    Returns:
        Them.
    """
    film, key, tag = slide.film is not None, slide.key, slide.tag
    return {
        "key": key,
        "thumb": thumb_path(key, tag),
        "photo": "" if film else tv_path(key, tag),
    }


def slides_view(desk: Desk) -> dict[str, object]:
    """The photos and videos of the show, for the phone's grid.

    Args:
        desk: The show.

    Returns:
        Each one's key, thumbnail and day; a video's address (empty when the TV
        cannot play it) and its format, as the index names it.
    """
    slides = [
        {
            "key": slide.key,
            "thumb": relative(thumb_path(slide.key, slide.tag)),  # a video: its frame
            "day": slide.day,
            "film": relative(film_path(slide)),
            "format": "" if slide.film is None else slide.film.label,
            "folder": slide.folder,  # its group on the remote (0832)
            "photo": "" if slide.film else relative(tv_path(slide.key, slide.tag)),
            "path": slide.path,  # who is on it, in the large view (0830)
        }
        for slide in desk.show.slides
    ]
    return {"slides": slides, "events": events_view(desk.show.slides)}


def events_view(slides: tuple[Slide, ...]) -> list[dict[str, str]]:
    """The events of the show, one per folder, in the order of their first photo.

    Args:
        slides: The show's slides.

    Returns:
        Each one's folder (its key), name and period: two runs of one folder are one.
    """
    events: dict[str, dict[str, str]] = {}
    for slide in slides:
        chapter = slide.chapter
        if slide.folder not in events:
            name, period = (
                ("", "") if chapter is None else (chapter.name, chapter.period)
            )
            events[slide.folder] = {
                "folder": slide.folder,
                "name": name,
                "period": period,
            }
    return list(events.values())


@dataclass(frozen=True, slots=True)
class ShowPictures:
    """Makes the pictures of the show's photos, in the worker pool."""

    keys: frozenset[int]
    thumbs: Pictures  # the search's: thumbnails kept in the cache folder
    screen: ScreenJob
    executor: Executor

    async def answer(
        self, request: Request, *, tv_only: bool = False
    ) -> Response | None:
        """Serve a thumbnail, a TV picture or a video of the show.

        Args:
            request: The request.
            tv_only: A TV asks: its pictures and videos only.

        Returns:
            The JPEG or the video (404 for a file not in the show, or one that
            cannot be shown); None when the path names none.
        """
        path = request.path
        if path.startswith(FILM_PREFIX):
            return await film_response(request, self.film_source)
        prefixes = (TV_PREFIX,) if tv_only else (TV_PREFIX, THUMB_PREFIX)
        prefix = next((start for start in prefixes if path.startswith(start)), None)
        if prefix is None or not path.endswith(JPEG):
            return None
        key = path.removeprefix(prefix).removesuffix(JPEG)
        if not key.isdigit() or int(key) not in self.keys:
            return Response(HTTPStatus.NOT_FOUND)
        if prefix == THUMB_PREFIX:
            return await self.thumbs.answer(path)
        photo = self.thumbs.source(key)
        if photo is None or await away_from(photo) is not None:
            return Response(HTTPStatus.NOT_FOUND)  # the TV passes it over
        render = self.screen.renderer()
        return await jpeg_response(self.executor, render, photo)

    def film_source(self, key: str) -> Path | None:
        """The file of a video of the show (`films` checks it is one).

        Args:
            key: The key, from the path.

        Returns:
            The file, in the container; None for a key not in the show.
        """
        if not key.isdigit() or int(key) not in self.keys:
            return None
        return self.thumbs.source(key)

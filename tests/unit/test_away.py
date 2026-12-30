"""0787, 0789: a file whose disk is unplugged or whose NAS sleeps says so, in time."""

from __future__ import annotations

import asyncio
import json
import threading
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
from http import HTTPStatus
from typing import TYPE_CHECKING
from urllib.parse import quote

import pytest
from PIL import Image

from media_hygiene.cli.home_folders import home_folders
from media_hygiene.index.descriptions import PhotoVersion
from media_hygiene.report import preview_cache
from media_hygiene.report.preview_cache import PreviewJob, cached_preview, kept_preview
from media_hygiene.review import file_part, reach
from media_hygiene.review.away import AWAY_PATH, away_response
from media_hygiene.review.http import ContentType, FilePart, Request, Response
from media_hygiene.review.lan_paths import phone_may
from media_hygiene.review.local_app import jpeg_response
from media_hygiene.review.originals import original_response
from media_hygiene.review.reach import forget_away, in_time, register_away
from media_hygiene.review.respond import Sending, write_response
from media_hygiene.review.videos import streamed
from media_hygiene.search.pictures import Pictures
from media_hygiene.search.stable_pictures import tile_pictures
from media_hygiene.search.thumbs import GRID_EDGE
from media_hygiene.services.whereabouts import AwayKind, Whereabouts
from tests.support.away import (
    NAS_MOUNTED,
    NAS_SILENT,
    STICK,
    asleep,
    away_runtime,
)

if TYPE_CHECKING:
    from collections.abc import Awaitable, Callable, Iterator
    from pathlib import Path

    from media_hygiene.services.runtime import Runtime


@pytest.fixture
def runtime(tmp_path: Path) -> Iterator[Runtime]:
    """The run, what it knows of its folders registered, forgotten after the test."""
    run = away_runtime(tmp_path)
    register_away(Whereabouts(run))
    yield run
    forget_away()


def _get(path: str, query: str = "") -> Request:
    """A `GET` from the page."""
    return Request("GET", path, {"host": "127.0.0.1"}, query=query)


def _why(host: str) -> str:
    """What the large view is told of a file."""
    answer = asyncio.run(away_response(_get(AWAY_PATH, f"path={quote(host)}")))
    assert answer.status is HTTPStatus.OK
    return str(json.loads(answer.body)["why"])


def test_each_folder_missing_says_its_own_reason(runtime: Runtime) -> None:
    """The stick by its host name; a NAS silent; nothing for a folder that is there."""
    assert _why(f"{STICK}\\2019\\a.jpg") == f"{STICK} is not plugged in."
    assert "NAS does not answer" in _why(f"{NAS_SILENT}\\a.jpg")
    assert not _why("C:\\Photos\\a.jpg")
    assert not _why("E:\\Photos2\\a.jpg")  # a longer name is another folder
    assert not _why("")
    assert not _why(f"{NAS_MOUNTED}\\a.jpg")
    register_away(asleep(runtime))
    assert "NAS does not answer" in _why(f"{NAS_MOUNTED}\\a.jpg")
    posted = Request("POST", AWAY_PATH, {})
    assert asyncio.run(away_response(posted)).status is HTTPStatus.METHOD_NOT_ALLOWED
    assert phone_may(_get(AWAY_PATH))


def test_nothing_registered_every_file_is_taken_for_readable() -> None:
    """A page rendered alone, a command without a server."""
    forget_away()
    assert not _why(f"{STICK}\\a.jpg")


@pytest.mark.parametrize("content", ["{", None])
def test_without_a_list_to_read_only_the_mounted_nas_are_watched(
    runtime: Runtime, content: str | None
) -> None:
    """A `docker run` typed by hand, a list cut short."""
    listed = next(runtime.locations.cache_dir.glob("*/folders.json"))
    if content is None:
        listed.unlink()
    else:
        listed.write_text(content, encoding="utf-8")
    where = asleep(runtime)
    assert where.folders() == ()
    away = where.away(runtime.mapper.to_container(f"{NAS_MOUNTED}\\a.jpg"))
    assert away is not None
    assert (away.host, away.kind) == (NAS_MOUNTED, AwayKind.NAS)


def test_the_list_is_read_again_after_a_few_seconds(runtime: Runtime) -> None:
    """Not at each tile; the list `mh` writes again is followed all the same."""
    now = [0.0]
    where = Whereabouts(runtime, clock=lambda: now[0])
    assert len(where.folders()) == 2
    next(runtime.locations.cache_dir.glob("*/folders.json")).unlink()
    assert len(where.folders()) == 2
    now[0] = 5.0
    assert where.folders() == ()


def _stick_photo(runtime: Runtime) -> PhotoVersion:
    """A photo of the stick, as the index still knows it."""
    return PhotoVersion(runtime.mapper.to_container(f"{STICK}\\a.jpg"), 10, 20)


class _One:
    """An index of one file, its key 1."""

    def __init__(self, photo: PhotoVersion) -> None:
        """Of this file."""
        self.photo = photo

    def source_of(self, key: int) -> PhotoVersion | None:
        """The file."""
        return self.photo if key == 1 else None


def _tile(photo: PhotoVersion, previews: Path) -> Response:
    """Ask the tile of a file as the library names it."""
    with ThreadPoolExecutor(1) as pool:
        pictures = Pictures(_One(photo), previews, pool)
        answer = asyncio.run(pictures.answer(tile_pictures(1, photo)["thumb"]))
    assert answer is not None
    return answer


def test_the_tile_of_an_unplugged_disk_is_its_kept_preview_else_a_drawing(
    runtime: Runtime, tmp_path: Path
) -> None:
    """Never a broken tile, and never kept by the browser: the disk may come back."""
    photo, previews = _stick_photo(runtime), tmp_path / "previews"
    drawn = _tile(photo, previews)
    assert (drawn.status, drawn.content_type) == (HTTPStatus.OK, ContentType.SVG)
    assert "Not plugged in" in drawn.body.decode()
    job = PreviewJob(photo.path, GRID_EDGE, previews)
    previews.mkdir()
    name = preview_cache.preview_key(job, photo.size, photo.mtime_ns)
    (previews / name).write_bytes(b"kept")
    shown = _tile(photo, previews)
    assert (shown.body, shown.content_type) == (b"kept", ContentType.JPEG)
    assert not drawn.cacheable
    assert not shown.cacheable
    assert not shown.max_age


def test_a_preview_marked_as_failed_is_not_shown_as_a_picture(tmp_path: Path) -> None:
    """An empty marker, or no cache folder: the drawing."""
    job = PreviewJob(tmp_path / "a.jpg", 10, tmp_path)
    (tmp_path / preview_cache.preview_key(job, 1, 2)).touch()
    assert kept_preview(job, 1, 2) is None
    assert kept_preview(PreviewJob(job.source, 10, None), 1, 2) is None


def test_a_disk_pulled_out_during_a_read_leaves_no_failure_behind(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The marker would hide the picture for a day once the disk is back."""
    source, folder = tmp_path / "a.jpg", tmp_path / "previews"
    source.write_bytes(b"photo")

    def pulled(path: Path, _edge: int) -> None:
        """The disk goes while the photo is decoded."""
        path.unlink()

    monkeypatch.setattr(preview_cache, "jpeg_preview", pulled)
    assert cached_preview(PreviewJob(source, 10, folder)) is None
    assert not folder.exists()


def test_an_original_out_of_reach_opens_a_page_saying_why(runtime: Runtime) -> None:
    """In its own tab: 503, the reason, what brings it back; a review's tile, drawn."""
    photo = _stick_photo(runtime).path
    page = asyncio.run(original_response("/original/1.jpg", lambda _key: photo))
    assert page.status is HTTPStatus.SERVICE_UNAVAILABLE
    assert "E:\\Photos is not plugged in." in page.body.decode()
    assert "Plug it in" in page.body.decode()
    with ThreadPoolExecutor(1) as pool:
        tile = asyncio.run(jpeg_response(pool, lambda _path: b"", photo))
    assert tile.content_type is ContentType.SVG
    film = asyncio.run(streamed(_get("/video/1.mp4"), photo, ContentType.MP4))
    assert film.status is HTTPStatus.NOT_FOUND


def test_the_folders_list_names_them_without_asking_the_nas(runtime: Runtime) -> None:
    """The sidebar of every page: each one said; a NAS neither read nor waited for."""
    asked: list[Path] = []
    where = Whereabouts(runtime)
    where.gate.look = asked.append
    register_away(where)
    notes = {folder.path: (folder.note, folder.ok) for folder in home_folders(runtime)}
    assert notes[STICK] == ("Not plugged in", False)
    assert notes[NAS_SILENT] == ("NAS not reachable", False)
    assert notes[NAS_MOUNTED] == ("Found", True)
    assert not asked
    where.gate.silent(runtime.mapper.to_container(NAS_MOUNTED))
    notes = {folder.path: (folder.note, folder.ok) for folder in home_folders(runtime)}
    assert notes[NAS_MOUNTED] == ("NAS not reachable", False)


def test_a_read_the_nas_never_ends_is_left_and_the_nas_is_silent(
    runtime: Runtime, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The page goes on; the two places taken, a third read does not start."""
    monkeypatch.setattr(reach, "READ_S", 0.05)
    where, wakes = Whereabouts(runtime), threading.Event()
    register_away(where)
    photo = runtime.mapper.to_container(f"{NAS_MOUNTED}\\a.jpg")
    started: list[int] = []

    def hang() -> None:
        """A read that ends only when the NAS wakes up, badly."""
        started.append(1)
        wakes.wait(5)
        raise OSError

    async def read_all() -> list[BaseException | None]:
        """Three reads at once, and a local one."""
        reads = (
            in_time(photo, lambda: asyncio.to_thread(hang)) for _number in range(3)
        )
        ended = await asyncio.gather(*reads, return_exceptions=True)
        local = runtime.mapper.to_container("C:\\Photos\\a.jpg")
        assert await in_time(local, lambda: asyncio.sleep(0, "read")) == "read"
        wakes.set()
        return ended

    ended = asyncio.run(read_all())
    assert [type(error) for error in ended] == [TimeoutError] * 3
    assert len(started) == 2
    assert not where.gate.heard(runtime.mapper.to_container(NAS_MOUNTED))


def test_a_video_whose_nas_falls_asleep_ends_short(
    runtime: Runtime, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The browser sees a short answer: the connection is closed, nothing hangs."""
    film = runtime.mapper.to_container(f"{NAS_MOUNTED}\\a.mp4")
    film.write_bytes(b"0123456789")
    calls: list[int] = []

    async def asleep_at_the_second[T](
        path: Path, work: Callable[[], Awaitable[T]]
    ) -> T:
        """The file opened, then no answer to the read; closing it still works."""
        calls.append(1)
        if len(calls) == 2:
            raise TimeoutError
        return await in_time(path, work)

    async def sent() -> tuple[bool, bytes]:
        """What the browser receives of the film, and whether it was all of it."""
        answer = Response(HTTPStatus.OK, part=FilePart(film, 2, 5, 10))
        whole: list[bool] = []

        async def serve(_reader: object, writer: asyncio.StreamWriter) -> None:
            """Send it."""
            whole.append(await write_response(writer, answer, Sending(keep=True)))
            writer.close()

        server = await asyncio.start_server(serve, "127.0.0.1", 0)
        port = server.sockets[0].getsockname()[1]
        reader, writer = await asyncio.open_connection("127.0.0.1", port)
        received = await reader.read()
        writer.close()
        server.close()
        return whole[0], received

    whole, received = asyncio.run(sent())
    assert whole
    assert received.endswith(b"\r\n\r\n23456")
    monkeypatch.setattr(file_part, "in_time", asleep_at_the_second)
    whole, received = asyncio.run(sent())
    assert not whole
    assert received.endswith(b"\r\n\r\n")  # its head alone


def test_the_large_photo_of_a_folder_there_is_decoded(
    runtime: Runtime, tmp_path: Path
) -> None:
    """Nothing changes for the photos within reach."""
    path = runtime.mapper.to_container("C:\\Photos\\a.jpg")
    with closing(Image.new("RGB", (40, 30), "red")) as image:
        image.save(path)
    stat = path.stat()
    photo = PhotoVersion(path, stat.st_size, stat.st_mtime_ns)
    assert _tile(photo, tmp_path / "previews").content_type is ContentType.JPEG

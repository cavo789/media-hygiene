"""0313: a picture a page cannot show is explained once in the window of `mh`."""

from __future__ import annotations

import asyncio
from concurrent.futures import ThreadPoolExecutor
from concurrent.futures.process import BrokenProcessPool
from http import HTTPStatus
from typing import TYPE_CHECKING, Final

import pytest

from media_hygiene.report.preview_cache import PreviewPool
from media_hygiene.review import preview_failure
from media_hygiene.review.local_app import jpeg_response
from tests.support.page_render import render_page

if TYPE_CHECKING:
    from collections.abc import Callable
    from pathlib import Path

_DIED: Final = "a worker died"


@pytest.fixture(autouse=True)
def _nothing_said(monkeypatch: pytest.MonkeyPatch) -> None:
    """No file named by another test."""
    monkeypatch.setattr(preview_failure, "_SAID", set())


def _asked(source: Path, render: Callable[[Path], bytes | None]) -> HTTPStatus:
    """Ask for the preview twice, as the page does; the last status."""

    async def twice() -> HTTPStatus:
        with ThreadPoolExecutor(1) as pool:
            await jpeg_response(pool, render, source)
            return (await jpeg_response(pool, render, source)).status

    return asyncio.run(twice())


def test_a_missing_and_a_damaged_file_say_why_once(
    tmp_path: Path, caplog: pytest.LogCaptureFixture
) -> None:
    """Gone from the PC, or read but no picture: one line each, 404."""
    damaged = tmp_path / "damaged.jpg"
    damaged.write_bytes(b"not a picture")
    with ThreadPoolExecutor(1) as pool:
        render = PreviewPool(pool).renderer(100)
        for source in (tmp_path / "gone.jpg", damaged):
            assert _asked(source, render) is HTTPStatus.NOT_FOUND
    gone, bad = caplog.messages
    assert "gone.jpg" in gone
    assert "No such file" in gone
    assert "damaged.jpg" in bad
    assert "not decoded" in bad


def test_a_dead_worker_is_named(
    tmp_path: Path, caplog: pytest.LogCaptureFixture
) -> None:
    """A pool broken by a dead worker: 503, said once for them all, no traceback."""

    def dead(_source: Path) -> bytes | None:
        raise BrokenProcessPool(_DIED)

    for name in ("a.jpg", "b.jpg"):
        assert _asked(tmp_path / name, dead) is HTTPStatus.SERVICE_UNAVAILABLE
    (line,) = caplog.messages
    assert f"BrokenProcessPool: {_DIED}" in line
    assert caplog.records[0].exc_info is None


@pytest.mark.parametrize(
    "template",
    [
        "phone_review.html.j2",
        "import_pick.html.j2",
        "quarantine.html.j2",
        "repair.html.j2",
        "straighten.html.j2",
        "unwanted_review.html.j2",
        "review.html.j2",
        "search.html.j2",
        "person.html.j2",
        "album_edit.html.j2",
    ],
)
def test_every_page_of_tiles_asks_a_failed_picture_again(template: str) -> None:
    """The shared picture, once, used by the page's own cards."""
    page = render_page(template)
    assert page.count("function cardPicture(") == 1
    assert page.count("cardPicture(") > 1
    assert page.count('element("div", "empty", "📷")') == 0

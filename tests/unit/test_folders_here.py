"""0813: the folders of `mh`, handed by the host in a file, shown in the page."""

from __future__ import annotations

import asyncio
import codecs
import json
from datetime import UTC, datetime
from http import HTTPStatus
from typing import TYPE_CHECKING, Final

import pytest

from media_hygiene.cli.menu_steps import full_catalog
from media_hygiene.constants import Locale
from media_hygiene.i18n import using
from media_hygiene.review.http import Request
from media_hygiene.review.step_watch import FOLDERS_PAGE, served_here
from media_hygiene.services.console_here import ReadOnlyHere, console_page_path
from media_hygiene.services.folders_handed import (
    HANDED_FOLDER,
    HANDED_NAME,
    FolderState,
    read_handed,
)
from media_hygiene.services.folders_here import folders_page
from media_hygiene.services.fresh_runtime import FreshRuntime
from tests.support.runtime import make_locations, make_runtime

if TYPE_CHECKING:
    from pathlib import Path

_CHECKED: Final = "2026-01-02T03:04:05Z"
_PHOTOS: Final = "C:\\Photos\\L'été 2019"
_GONE: Final = "E:\\Old <b>disk</b>"
_NAS: Final = "\\\\NAS\\Photos"
_LIST: Final = {
    "version": 1,
    "checked": _CHECKED,
    "photos": [
        {"path": _PHOTOS, "state": "found"},
        {"path": _GONE, "state": "absent"},
    ],
    "backups": [{"path": _NAS, "state": "silent"}],
    "quarantines": [{"path": "C:\\quarantine", "state": "unborn"}],
}


def _hand(tmp_path: Path, raw: bytes) -> None:
    """Write the file as `mh` hands it."""
    folder = make_locations(tmp_path).cache_dir / HANDED_FOLDER
    folder.mkdir(parents=True, exist_ok=True)
    (folder / HANDED_NAME).write_bytes(raw)


def _page(tmp_path: Path) -> str:
    """The page of the home server."""
    return folders_page(make_runtime(make_locations(tmp_path))).decode()


def _json(**changed: object) -> bytes:
    """The list, some of its values changed."""
    return json.dumps({**_LIST, **changed}, ensure_ascii=False).encode()


def test_each_folder_is_shown_with_its_state(tmp_path: Path) -> None:
    """Photos, backups, quarantines; a name is text, never markup; the moment said."""
    _hand(tmp_path, _json())
    page = _page(tmp_path)
    assert "L&#39;été 2019</code></td><td>found</td>" in page
    assert "Old &lt;b&gt;disk&lt;/b&gt;</code>" in page
    assert '<td class="absent">not found: is its disk plugged in?</td>' in page
    assert "\\\\NAS\\Photos</code>" in page
    assert "the NAS did not answer, or refused the password" in page
    assert "not created yet: the first clean creates it" in page
    assert "Checked by mh on this computer: 2026-01-0" in page
    assert "days ago)" in page  # an old list says its age


def test_a_byte_order_mark_is_accepted(tmp_path: Path) -> None:
    """Windows PowerShell 5.1 adds one with `Set-Content -Encoding UTF8`."""
    _hand(tmp_path, codecs.BOM_UTF8 + _json())
    handed = read_handed(make_locations(tmp_path).cache_dir)
    assert handed is not None
    assert handed.photos[0].path == _PHOTOS
    assert handed.photos[0].state is FolderState.FOUND
    assert handed.checked == datetime(2026, 1, 2, 3, 4, 5, tzinfo=UTC)


def test_without_a_list_the_page_says_why(tmp_path: Path) -> None:
    """An older `mh`, or a `docker run` typed: said, with what to do."""
    page = _page(tmp_path)
    assert "mh handed no list of folders to this page." in page
    assert "mh update" in page


@pytest.mark.parametrize(
    "raw",
    [
        b"",
        _json()[:40],
        b"[]",
        b"\xff\xfe\xfa",
        _json(version=2),
        _json(photos={"path": "C:\\Photos", "state": "found"}),
        _json(photos=[{"path": "C:\\Photos", "state": "?"}]),
        _json(checked="yesterday"),
    ],
)
def test_a_list_that_cannot_be_read_is_said(tmp_path: Path, raw: bytes) -> None:
    """Cut, empty, of another version: one line, no traceback, no folder."""
    _hand(tmp_path, raw)
    page = _page(tmp_path)
    assert "The list of folders mh handed to this page cannot be read." in page
    assert "Traceback" not in page
    assert "C:\\Photos" not in page


def test_a_folder_in_place_of_the_file_is_said(tmp_path: Path) -> None:
    """Docker makes a folder of a mount whose source it cannot see."""
    folder = make_locations(tmp_path).cache_dir / HANDED_FOLDER / HANDED_NAME
    folder.mkdir(parents=True)
    assert "cannot be read" in _page(tmp_path)


def test_the_page_speaks_french(tmp_path: Path) -> None:
    """The states in the words of `mh folders`."""
    _hand(tmp_path, _json())
    with using(Locale.FR):
        page = _page(tmp_path)
    assert "Vérifié par mh sur cet ordinateur" in page


def test_the_step_of_the_home_page_opens_it(tmp_path: Path) -> None:
    """On the home page, a plain link; read again at each request; only `GET`."""
    step = full_catalog().step("folders")
    assert step.web
    assert served_here(("folders",)) == FOLDERS_PAGE == console_page_path("folders")
    assert served_here(("folders", "add")) is None
    here = ReadOnlyHere(FreshRuntime(make_runtime(make_locations(tmp_path))))

    def answer(method: str, path: str) -> tuple[HTTPStatus, bytes]:
        request = Request(method, path, {"host": "127.0.0.1"})
        reply = asyncio.run(here.handle(request))
        return reply.status, reply.body

    assert b"handed no list" in answer("GET", FOLDERS_PAGE)[1]
    _hand(tmp_path, _json())
    status, body = answer("GET", FOLDERS_PAGE)
    assert status == HTTPStatus.OK
    assert _PHOTOS.split("'")[1].encode() in body
    assert answer("GET", "/console/folders")[0] == HTTPStatus.SEE_OTHER
    assert answer("POST", FOLDERS_PAGE)[0] == HTTPStatus.METHOD_NOT_ALLOWED

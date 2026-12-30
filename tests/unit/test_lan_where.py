"""The network the page opens to: another one than home asks first (0685)."""

from __future__ import annotations

import asyncio
import json
from http import HTTPStatus
from typing import TYPE_CHECKING, Final

import pytest

from media_hygiene.constants import ExitCode
from media_hygiene.review.doors import Door
from media_hygiene.review.ending import Ending
from media_hygiene.review.http import Request, Response
from media_hygiene.review.lan import LanAccess
from media_hygiene.review.lan_address import LAN_VPN_VARIABLE
from media_hygiene.review.lan_app import LanApp
from media_hygiene.review.lan_paths import LAN_PATH
from media_hygiene.review.lan_phones import PhoneBook, phone_book
from media_hygiene.review.lan_problem import LAN_PROBLEM_VARIABLE, with_problem
from media_hygiene.review.lan_where import (
    LAN_AWAY_VARIABLE,
    OPEN_PATH,
    Away,
    away,
)
from media_hygiene.services import home
from tests.support.asset_pages import page_text

if TYPE_CHECKING:
    from pathlib import Path

_PC: Final = {"host": "127.0.0.1:8088", "content-type": "application/json"}


class _Home:
    """The home page: 404 to what it does not know."""

    async def handle(self, request: Request) -> Response:
        """Answer nothing."""
        del request
        return Response(HTTPStatus.NOT_FOUND)


def _post(ending: Ending, how: object, door: Door = Door.PC) -> HTTPStatus:
    body = json.dumps({"as": how}).encode()
    request = Request("POST", OPEN_PATH, _PC, body, door)
    return asyncio.run(with_problem(_Home(), ending).handle(request)).status


@pytest.mark.parametrize(
    ("how", "code"),
    [
        ("once", ExitCode.LAN_ONCE),
        ("paired", ExitCode.LAN_PAIRED),
        ("home", ExitCode.LAN_HOME),
    ],
)
def test_the_answer_ends_the_page_with_its_code(
    monkeypatch: pytest.MonkeyPatch, how: str, code: ExitCode
) -> None:
    """`mh` reads it, opens the network, and starts the page again."""
    monkeypatch.setenv(LAN_PROBLEM_VARIABLE, "other")
    ending = Ending()
    assert _post(ending, how) is HTTPStatus.OK
    assert ending.asked == code


@pytest.mark.parametrize("how", ["", "always", None, ["once"]])
def test_another_word_opens_nothing(
    monkeypatch: pytest.MonkeyPatch, how: object
) -> None:
    """400, the page still there."""
    monkeypatch.setenv(LAN_PROBLEM_VARIABLE, "other")
    ending = Ending()
    assert _post(ending, how) is HTTPStatus.BAD_REQUEST
    assert ending.asked is None


@pytest.mark.parametrize(
    ("problem", "door"),
    [("other", Door.LAN), ("none", Door.PC), ("public", Door.PC), ("", Door.PC)],
)
def test_only_the_pc_answers_and_only_when_asked(
    monkeypatch: pytest.MonkeyPatch, problem: str, door: Door
) -> None:
    """Never a device of the network, whatever `Host` it writes; never unasked."""
    monkeypatch.setenv(LAN_PROBLEM_VARIABLE, problem)
    ending = Ending()
    assert _post(ending, "home", door) is HTTPStatus.NOT_FOUND
    assert ending.asked is None


def test_another_site_answers_nothing(monkeypatch: pytest.MonkeyPatch) -> None:
    """A page of another site in the PC's browser cannot open the door."""
    monkeypatch.setenv(LAN_PROBLEM_VARIABLE, "other")
    ending = Ending()
    headers = {**_PC, "origin": "http://evil.example"}
    request = Request("POST", OPEN_PATH, headers, b'{"as": "home"}')
    answer = asyncio.run(with_problem(_Home(), ending).handle(request))
    assert answer.status is HTTPStatus.FORBIDDEN
    assert ending.asked is None


@pytest.mark.parametrize("how", ["", "paired", "new", "anything"])
def test_the_devices_of_home_are_strangers_elsewhere(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, how: str
) -> None:
    """Their cookie opens nothing on another network, unless the user said so."""
    monkeypatch.setenv("MEDIA_HYGIENE_LAN_DIR", str(tmp_path))
    token = PhoneBook(tmp_path).add("Phone")
    assert token is not None
    monkeypatch.setenv(LAN_AWAY_VARIABLE, how)
    book = phone_book(secure=True)
    assert (book is not None and book.knows(token)) is (how in {"", "paired"})
    assert PhoneBook(tmp_path).knows(token)  # still paired for home


def test_an_unknown_word_is_the_strict_one(monkeypatch: pytest.MonkeyPatch) -> None:
    """A newer or older `mh` never opens more than asked."""
    monkeypatch.setenv(LAN_AWAY_VARIABLE, "x")
    assert away() is Away.NEW
    monkeypatch.delenv(LAN_AWAY_VARIABLE)
    assert away() is None


def test_the_card_says_where_the_page_is_open(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Another network, a VPN, and the chapter of the documentation."""
    monkeypatch.setenv(LAN_AWAY_VARIABLE, "new")
    monkeypatch.setenv(LAN_VPN_VARIABLE, "1")
    app = LanApp(_Home(), LanAccess("100.64.0.1", 8088, b"x" * 32), b"")
    request = Request("GET", LAN_PATH, {"host": "127.0.0.1:8088"})
    card = json.loads(asyncio.run(app.handle(request)).body)
    assert (card["away"], card["vpn"], card["open"]) == ("new", True, OPEN_PATH)
    assert "away-from-home" in card["awayHelp"]
    page = page_text(home.home_page())
    for name in ("lanOther", "lanOnce", "lanHome", "lanAccept", "lanNoVpn"):
        assert f'id="{name}"' in page

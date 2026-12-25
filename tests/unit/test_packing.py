"""Text answers compressed (0672): when, the length announced, what never is."""

from __future__ import annotations

import asyncio
import gzip
from http import HTTPStatus
from typing import TYPE_CHECKING, Final

import pytest

from media_hygiene.review.connection import serve_connection
from media_hygiene.review.http import ContentType, FilePart, Request, Response
from media_hygiene.review.lan import LanAccess
from media_hygiene.review.lan_card import lan_response
from media_hygiene.review.nonce import NONCE_MARK
from media_hygiene.review.packing import SMALLEST, accepts_gzip
from media_hygiene.review.page_files import KEPT_S

if TYPE_CHECKING:
    from pathlib import Path

_LONG: Final = b"a line of text\n" * 5000
_GZIP: Final = "Accept-Encoding: gzip, deflate, br"


type Answer = tuple[int, dict[str, str], bytes]


def _asked(response: Response, *requests: str) -> list[Answer]:
    """The answers read off one connection, each by its announced length."""

    async def handle(_request: Request) -> Response:
        return response

    async def served() -> bytes:
        server = await asyncio.start_server(
            lambda reader, writer: serve_connection(reader, writer, handle),
            "127.0.0.1",
            0,
        )
        async with server:
            port = server.sockets[0].getsockname()[1]
            reader, writer = await asyncio.open_connection("127.0.0.1", port)
            writer.write(
                "".join(f"{text}\r\nHost: x\r\n\r\n" for text in requests).encode()
            )
            writer.write_eof()  # nothing more to ask: the server ends after the last
            sent = await asyncio.wait_for(reader.read(), 5)
            writer.close()
        return sent

    left = asyncio.run(served())
    answers: list[Answer] = []
    for text in requests:
        head, _blank, left = left.partition(b"\r\n\r\n")
        status, *lines = head.decode().split("\r\n")
        headers = {
            n.lower(): v.strip() for n, _c, v in (x.partition(":") for x in lines)
        }
        size = 0 if text.startswith("HEAD") else int(headers["content-length"])
        answers.append((int(status.split()[1]), headers, left[:size]))
        left = left[size:]
    assert left == b""
    return answers


def _get(response: Response, *headers: str, verb: str = "GET") -> Answer:
    """One answer."""
    return _asked(response, "\r\n".join((f"{verb} / HTTP/1.1", *headers)))[0]


def _text(body: bytes = _LONG, **given: object) -> Response:
    """A page."""
    return Response(HTTPStatus.OK, body, ContentType.HTML, **given)  # type: ignore[arg-type]


@pytest.mark.parametrize("size", [SMALLEST, 20_000, 200_000])
def test_a_text_comes_compressed_at_its_exact_length(size: int) -> None:
    """Small ones at once, big ones in a thread: the same bytes once unpacked."""
    body = (b"abcdefghij" * (size // 10 + 1))[:size]
    _status, headers, got = _get(_text(body), _GZIP)
    assert headers["content-encoding"] == "gzip"
    assert headers["vary"] == "Accept-Encoding"
    assert len(got) < size
    assert gzip.decompress(got) == body


def test_answers_follow_each_other_on_one_connection() -> None:
    """0676: compressed, as it is, its head alone: each ends where it says."""
    get, head = f"GET / HTTP/1.1\r\n{_GZIP}", f"HEAD / HTTP/1.1\r\n{_GZIP}"
    answers = _asked(_text(), get, "GET / HTTP/1.1", head, get)
    first, plain, bare, last = (answers[index] for index in range(4))
    assert gzip.decompress(first[2]) == gzip.decompress(last[2]) == plain[2] == _LONG
    assert bare[1]["content-length"] == first[1]["content-length"]
    assert bare[1]["content-encoding"] == "gzip"
    assert "content-encoding" not in plain[1]
    assert plain[1]["vary"] == "Accept-Encoding"


def test_the_nonce_is_drawn_before_the_page_is_compressed() -> None:
    """The header's nonce is the one inside."""
    page = f'<script nonce="{NONCE_MARK}"></script>'.encode() + _LONG
    _status, headers, body = _get(_text(page), _GZIP)
    nonce = headers["content-security-policy"].split("'nonce-")[1].split("'")[0]
    assert f'nonce="{nonce}"'.encode() in gzip.decompress(body)


def test_a_kept_file_is_compressed_once() -> None:
    """A page's file: the same bytes at each request."""
    file = Response(HTTPStatus.OK, _LONG, ContentType.CSS, max_age=KEPT_S)
    answers = _asked(file, *(f"GET / HTTP/1.1\r\n{_GZIP}",) * 2)
    _status, headers, first = answers[0]
    assert first == answers[1][2]
    assert headers["cache-control"] == f"private, max-age={KEPT_S}, immutable"
    assert gzip.decompress(first) == _LONG


@pytest.mark.parametrize(
    ("response", "asked"),
    [
        (_text(b"x" * (SMALLEST - 1)), _GZIP),
        (_text(), f"{_GZIP}\r\nRange: bytes=0-10"),
        (_text(), "Accept-Encoding: br, gzip;q=0"),
        (_text(secret=True), _GZIP),
        (Response(HTTPStatus.OK, _LONG, ContentType.JPEG), _GZIP),
        (Response(HTTPStatus.OK, _LONG, ContentType.BINARY), _GZIP),
    ],
    ids=["small", "range", "refused", "secret", "picture", "zip"],
)
def test_what_is_sent_as_it_is(response: Response, asked: str) -> None:
    """The body itself, its own length."""
    _status, headers, body = _get(response, asked)
    assert "content-encoding" not in headers
    assert body == response.body


def test_a_part_of_a_file_is_never_compressed(tmp_path: Path) -> None:
    """206: the bytes asked for, whatever the type."""
    file = tmp_path / "notes.txt"
    file.write_bytes(_LONG)
    part = FilePart(file, 10, 2000, len(_LONG))
    response = Response(HTTPStatus.PARTIAL_CONTENT, part=part)
    _status, headers, body = _get(response, _GZIP)
    assert "content-encoding" not in headers
    assert body == _LONG[10:2010]


@pytest.mark.parametrize(
    ("given", "taken"),
    [
        ("gzip", True),
        ("GZIP ; q=0.5", True),
        ("*", True),
        ("*, gzip;q=0", False),
        ("*;q=0", False),
        ("gzip;q=0.0", False),
        ("gzip;q=x", False),
        ("br, deflate", False),
        ("", False),
    ],
)
def test_what_the_browser_takes(given: str, *, taken: bool) -> None:
    """`Accept-Encoding`, its weights read."""
    assert accepts_gzip(Request("GET", "/", {"accept-encoding": given})) is taken


def test_the_pairing_codes_are_never_compressed() -> None:
    """The PC's card holds both codes: its length says nothing of them (BREACH)."""
    card = lan_response(LanAccess("192.168.1.20", 8088, b"s" * 32))
    assert len(card.body) > SMALLEST
    _status, headers, body = _get(card, _GZIP)
    assert "content-encoding" not in headers
    assert body == card.body

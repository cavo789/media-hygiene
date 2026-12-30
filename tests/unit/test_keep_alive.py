"""Several requests on one connection (0676): their framing, their end, their rights."""

from __future__ import annotations

import asyncio
import contextlib
import json
import ssl
import time
from dataclasses import dataclass, field, replace
from http import HTTPStatus
from typing import TYPE_CHECKING, Final, cast

import pytest

from media_hygiene.review import connection, kept, reading
from media_hygiene.review.connection import MAX_REQUESTS, Served, serve_within
from media_hygiene.review.doors import LAN_DOOR_VARIABLE
from media_hygiene.review.file_part import CHUNK
from media_hygiene.review.http import FilePart, Request, Response
from media_hygiene.review.kept import KeptConnections
from media_hygiene.review.lan import COOKIE_NAME, LanAccess
from media_hygiene.review.lan_app import LanApp
from media_hygiene.review.lan_gate import PER_ADDRESS, PER_DOOR, DoorGate, gated
from media_hygiene.review.lan_phones import PhoneBook
from media_hygiene.review.lan_tls import certificates, server_context
from media_hygiene.review.listen import lan_handle, listening
from media_hygiene.review.respond import RUN_HEADER, RUN_TAG
from media_hygiene.share.album_link_door import LINK_PREFIX, AlbumLinkDoor

if TYPE_CHECKING:
    from collections.abc import AsyncIterator, Awaitable, Callable, Sequence
    from pathlib import Path

    from media_hygiene.share.album_shelf import AlbumShelf

    type Handle = Callable[[Request], Awaitable[Response]]

_LOOPBACK: Final = "127.0.0.1"
_ADDRESS: Final = "192.168.1.20"
_LAN_HOST: Final = f"{_ADDRESS}:8088"
_SOON: Final = 5.0  # seconds: far under any time limit of the server
_BROWSER: Final = 6  # connections of a browser to one host
_ALBUM: Final = "Holidays"


@dataclass(slots=True)
class _Seen:
    """A handler that keeps what it was asked and answers the path."""

    asked: list[Request] = field(default_factory=list)

    async def handle(self, request: Request) -> Response:
        """Answer the path, and the body when there is one."""
        self.asked.append(request)
        return Response(HTTPStatus.OK, request.path.encode() + request.body)

    @property
    def paths(self) -> list[str]:
        """The paths asked for, in order."""
        return [request.path for request in self.asked]


@dataclass(slots=True)
class _Client:
    """A connection of a browser: sends bytes, reads one answer by its length."""

    reader: asyncio.StreamReader
    writer: asyncio.StreamWriter

    async def answer(
        self, *, bodiless: bool = False
    ) -> tuple[int, dict[str, str], bytes]:
        """Read exactly one answer."""
        async with asyncio.timeout(_SOON):
            raw = await self.reader.readuntil(b"\r\n\r\n")
            status, *lines = raw.decode("latin-1").strip().split("\r\n")
            headers = {
                name.lower(): value.strip()
                for name, _colon, value in (line.partition(":") for line in lines)
            }
            length = 0 if bodiless else int(headers.get("content-length", "0"))
            body = await self.reader.readexactly(length)
        return int(status.split()[1]), headers, body

    async def ask(
        self, target: str, *headers: str, bodiless: bool = False
    ) -> tuple[int, dict[str, str], bytes]:
        """Send a request (`GET` unless the target says) and read its answer."""
        line = target if " " in target else f"GET {target}"
        self.writer.write(
            "\r\n".join((f"{line} HTTP/1.1", "Host: x", *headers, "", "")).encode()
        )
        return await self.answer(bodiless=bodiless)

    async def over(self) -> bool:
        """The server closed the connection, nothing more sent."""
        async with asyncio.timeout(_SOON):
            try:
                return await self.reader.read() == b""
            except ConnectionError:
                return True


@contextlib.asynccontextmanager
async def _client(port: int) -> AsyncIterator[_Client]:
    reader, writer = await asyncio.open_connection(_LOOPBACK, port)
    try:
        yield _Client(reader, writer)
    finally:
        writer.close()
        with contextlib.suppress(ConnectionError):
            await writer.wait_closed()


@contextlib.asynccontextmanager
async def _connected(served: Served) -> AsyncIterator[_Client]:
    server = await asyncio.start_server(
        lambda reader, writer: serve_within(reader, writer, served), _LOOPBACK, 0
    )
    async with server, _client(server.sockets[0].getsockname()[1]) as client:
        yield client


def test_several_requests_on_one_connection() -> None:
    """GET, POST with a body, 304, HEAD, 204 and 404: each answer ends where it says."""
    seen = _Seen()

    async def handle(request: Request) -> Response:
        if request.path == "/none":
            return Response(HTTPStatus.NO_CONTENT, b"never sent")
        if request.path == "/missing":
            return Response(HTTPStatus.NOT_FOUND)
        return await seen.handle(request)

    async def scenario() -> None:
        async with _connected(Served(handle)) as client:
            status, headers, body = await client.ask("/1")
            assert (status, body) == (200, b"/1")
            assert headers["connection"] == "keep-alive"
            assert headers["keep-alive"] == "timeout=14"
            assert headers[RUN_HEADER.lower()] == RUN_TAG.strip('"')
            client.writer.write(
                b"POST /2 HTTP/1.1\r\nHost: x\r\nContent-Length: 2\r\n\r\nab"
            )
            assert (await client.answer())[2] == b"/2ab"
            status, headers, _body = await client.ask("/3", f"If-None-Match: {RUN_TAG}")
            assert status == 304
            assert "content-length" not in headers
            status, headers, _body = await client.ask("HEAD /head", bodiless=True)
            assert (status, headers["content-length"]) == (200, "5")
            status, headers, _body = await client.ask("/none")
            assert status == 204
            assert "content-length" not in headers
            assert (await client.ask("/missing"))[0] == 404
            assert (await client.ask("/last"))[2] == b"/last"

    asyncio.run(scenario())
    assert seen.paths == ["/1", "/2", "/head", "/last"]


def test_requests_sent_at_once_are_answered_in_order() -> None:
    """Pipelined: the slow first one is answered first."""

    async def handle(request: Request) -> Response:
        if request.path == "/slow":
            await asyncio.sleep(0.05)
        return Response(HTTPStatus.OK, request.path.encode())

    async def scenario() -> list[bytes]:
        async with _connected(Served(handle)) as client:
            client.writer.write(
                b"".join(
                    f"GET {path} HTTP/1.1\r\nHost: x\r\n\r\n".encode()
                    for path in ("/slow", "/b", "/c")
                )
            )
            return [(await client.answer())[2] for _n in range(3)]

    assert asyncio.run(scenario()) == [b"/slow", b"/b", b"/c"]


def test_a_blank_line_after_a_body_is_skipped() -> None:
    """An old browser's: the next request is still read."""

    async def scenario() -> bytes:
        async with _connected(Served(_Seen().handle)) as client:
            client.writer.write(
                b"POST /a HTTP/1.1\r\nHost: x\r\nContent-Length: 1\r\n\r\nz\r\n"
            )
            await client.answer()
            return (await client.ask("/b"))[2]

    assert asyncio.run(scenario()) == b"/b"


_SECOND: Final = b"GET /smuggled HTTP/1.1\r\nHost: x\r\n\r\n"


@pytest.mark.parametrize(
    ("sent", "status"),
    [
        (b"nonsense\r\n\r\n", 400),
        (b"POST /x HTTP/1.1\r\nHost: x\r\nTransfer-Encoding: chunked\r\n\r\n", 501),
        (
            b"POST /x HTTP/1.1\r\nContent-Length: 0\r\nTransfer-Encoding: x\r\n\r\n",
            501,
        ),
        (b"GET /x HTTP/1.1\r\nContent-Length: 0\r\nContent-Length: 37\r\n\r\n", 400),
        (b"GET /x HTTP/1.1\r\nContent-Length: 0\r\ncontent-length: 0\r\n\r\n", 400),
        (b"GET /x HTTP/1.1\r\nHost: x\r\nHost: y\r\n\r\n", 400),
        (b"GET /x HTTP/1.1\r\nHost: x\r\nContent-Length : 37\r\n\r\n", 400),
        (b"GET /x HTTP/1.1\r\nHost: x\r\n Content-Length: 37\r\n\r\n", 400),
        (b"GET /x HTTP/1.1\r\nHost: x\r\nContent-Length: +5\r\n\r\n", 400),
        (b"GET /x HTTP/1.1\r\nHost: x\r\nContent-Length: \xb2\r\n\r\n", 400),
        (b"POST /x HTTP/1.1\r\nHost: x\r\nContent-Length: 99999999\r\n\r\n", 413),
    ],
)
def test_a_malformed_second_request_ends_the_connection(
    sent: bytes, status: int
) -> None:
    """Refused, and what follows it is never read as a request."""
    seen = _Seen()

    async def scenario() -> tuple[int, dict[str, str]]:
        async with _connected(Served(seen.handle)) as client:
            await client.ask("/first")
            client.writer.write(sent + _SECOND)
            answered, headers, _body = await client.answer()
            assert await client.over()
            return answered, headers

    answered, headers = asyncio.run(scenario())
    assert answered == status
    assert headers["connection"] == "close"
    assert seen.paths == ["/first"]


@pytest.mark.parametrize(
    ("request_head", "kept_open"),
    [
        ("GET / HTTP/1.1\r\nHost: x\r\nConnection: close", False),
        ("GET / HTTP/1.1\r\nHost: x\r\nConnection: Keep-Alive, Close", False),
        (
            "GET / HTTP/1.1\r\nHost: x\r\nConnection: close\r\nConnection: keep-alive",
            False,
        ),
        ("GET / HTTP/1.0\r\nHost: x", False),
        ("GET / HTTP/1.0\r\nHost: x\r\nConnection: keep-alive", True),
        ("GET / HTTP/1.1\r\nHost: x", True),
    ],
)
def test_the_browser_says_whether_it_keeps_the_connection(
    request_head: str, *, kept_open: bool
) -> None:
    """A TV's old browser (HTTP/1.0, or `close`) is served as before."""

    async def scenario() -> None:
        async with _connected(Served(_Seen().handle)) as client:
            client.writer.write(f"{request_head}\r\n\r\n".encode())
            status, headers, _body = await client.answer()
            assert status == 200
            assert headers["connection"] == ("keep-alive" if kept_open else "close")
            if kept_open:
                assert (await client.ask("/again"))[0] == 200
            else:
                assert await client.over()

    asyncio.run(scenario())


@pytest.mark.parametrize("status", [401, 403, 500])
def test_a_refusal_or_an_error_ends_the_connection(status: int) -> None:
    """A device not paired holds no seat of the door."""

    async def handle(_request: Request) -> Response:
        return Response(HTTPStatus(status), b"no")

    async def scenario() -> None:
        async with _connected(Served(handle)) as client:
            answered, headers, body = await client.ask("/")
            assert (answered, body) == (status, b"no")
            assert headers["connection"] == "close"
            assert await client.over()

    asyncio.run(scenario())


def test_a_part_of_a_file_keeps_the_connection_only_when_short_and_whole(
    tmp_path: Path,
) -> None:
    """A probe of a player: kept. A shrunk file, a long part: closed after it."""
    film = tmp_path / "film.mp4"
    film.write_bytes(b"x" * (CHUNK + 1))
    parts = {
        "/probe": FilePart(film, 1, 2, CHUNK + 1),
        "/long": FilePart(film, 0, CHUNK + 1, CHUNK + 1),
        "/shrunk": FilePart(film, CHUNK, 9, CHUNK + 9),
        "/gone": FilePart(tmp_path / "gone.mp4", 0, 9, 9),
    }

    async def handle(request: Request) -> Response:
        return Response(HTTPStatus.PARTIAL_CONTENT, part=parts[request.path])

    async def scenario() -> None:
        async with _connected(Served(handle)) as client:
            _status, headers, body = await client.ask("/probe")
            assert (headers["connection"], body) == ("keep-alive", b"xx")
            assert (await client.ask("HEAD /probe", bodiless=True))[0] == 206
            _status, headers, body = await client.ask("/long")
            assert (headers["connection"], len(body)) == ("close", CHUNK + 1)
            assert await client.over()
        for path, sent in (("/shrunk", b"x"), ("/gone", b"")):
            async with _connected(Served(handle)) as client:
                with pytest.raises(asyncio.IncompleteReadError) as short:
                    await client.ask(path)
                assert short.value.partial == sent  # short, then the end

    asyncio.run(scenario())


def test_a_connection_ends_after_its_last_request(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """The last answer says `close`: the browser opens another connection."""
    monkeypatch.setattr(connection, "MAX_REQUESTS", 3)

    async def scenario() -> list[str]:
        async with _connected(Served(_Seen().handle)) as client:
            said = [(await client.ask("/"))[1]["connection"] for _n in range(3)]
            assert await client.over()
            return said

    assert asyncio.run(scenario()) == ["keep-alive", "keep-alive", "close"]
    assert MAX_REQUESTS * _BROWSER >= 200  # a page of tiles needs no second round


def test_an_idle_or_slow_connection_is_closed(monkeypatch: pytest.MonkeyPatch) -> None:
    """Idle after an answer: `KEEP_SECONDS`; a head begun: the door's head time."""
    monkeypatch.setattr(connection, "KEEP_SECONDS", 0.2)
    seen = _Seen()

    async def scenario() -> tuple[float, float]:
        async with _connected(Served(seen.handle)) as client:
            await client.ask("/")
            started = time.monotonic()
            assert await client.over()
            idle = time.monotonic() - started
        async with _connected(Served(seen.handle, head_seconds=0.3)) as client:
            await client.ask("/")
            started = time.monotonic()
            client.writer.write(b"GET /half HTTP/1.1\r\n")
            assert await client.over()
            return idle, time.monotonic() - started

    idle, slow = asyncio.run(scenario())
    assert 0.15 < idle < 2
    assert 0.25 < slow < 2
    assert seen.paths == ["/", "/"]


def test_a_head_cut_short_is_not_a_request() -> None:
    """The connection closed inside the headers: nothing is run."""
    seen = _Seen()

    async def scenario() -> None:
        async with _connected(Served(seen.handle)) as client:
            client.writer.write(b"POST /x HTTP/1.1\r\nHost: x\r\nContent-Le")
            client.writer.write_eof()
            assert await client.over()

    asyncio.run(scenario())
    assert not seen.asked


def _lan(gate: DoorGate, handle: Handle) -> Callable[..., Awaitable[None]]:
    served = Served(handle, kept=KeptConnections(gate))
    return gated(gate, lambda reader, writer: serve_within(reader, writer, served))


async def _phones(
    port: int, count: int, stack: contextlib.AsyncExitStack
) -> list[_Client]:
    """As many phones as asked open their page over 6 connections each, and stay."""
    clients = [
        await stack.enter_async_context(_client(port)) for _n in range(count * _BROWSER)
    ]
    for client in clients:
        assert (await client.ask("/tile"))[0] == 200
    return clients


def test_idle_phones_never_lock_out_another() -> None:
    """Three times the seats of one address, one phone after the other: all served."""
    gate = DoorGate()
    phones = 3 * PER_ADDRESS // _BROWSER

    async def scenario() -> int:
        async with contextlib.AsyncExitStack() as stack:
            server = await asyncio.start_server(
                _lan(gate, _Seen().handle), _LOOPBACK, 0
            )
            await stack.enter_async_context(server)
            port = server.sockets[0].getsockname()[1]
            for _phone in range(phones):
                await _phones(port, 1, stack)
            return gate.open

    waiting = asyncio.run(asyncio.wait_for(scenario(), 20))
    assert gate.reported() == []
    assert waiting <= PER_ADDRESS // 2 + _BROWSER
    assert gate.open == 0


def test_idle_connections_leave_every_seat_to_the_active_ones() -> None:
    """4 phones idle, then 8 loading at once behind one gateway: none is refused."""
    gate = DoorGate()
    release = asyncio.Event()

    async def handle(request: Request) -> Response:
        if request.path == "/busy":
            await release.wait()
        return Response(HTTPStatus.OK, b"ok")

    async def scenario() -> list[int]:
        async with contextlib.AsyncExitStack() as stack:
            server = await asyncio.start_server(_lan(gate, handle), _LOOPBACK, 0)
            await stack.enter_async_context(server)
            port = server.sockets[0].getsockname()[1]
            await _phones(port, 4, stack)
            busy = []
            for _n in range(PER_ADDRESS):
                client = await stack.enter_async_context(_client(port))
                client.writer.write(b"GET /busy HTTP/1.1\r\nHost: x\r\n\r\n")
                await asyncio.sleep(0.002)  # each one admitted before the next
                busy.append(client)
            release.set()
            return [(await client.answer())[0] for client in busy]

    assert asyncio.run(asyncio.wait_for(scenario(), 20)) == [200] * PER_ADDRESS
    assert gate.reported() == []


def test_a_crowded_door_makes_room_whatever_the_address() -> None:
    """The door half full, not the address: another device's waiting one is closed."""
    gate = DoorGate()

    async def scenario() -> bool:
        server = await asyncio.start_server(_lan(gate, _Seen().handle), _LOOPBACK, 0)
        async with server:
            port = server.sockets[0].getsockname()[1]
            reader, writer = await asyncio.open_connection(
                _LOOPBACK, port, local_addr=("127.0.0.2", 0)
            )
            other = _Client(reader, writer)
            assert (await other.ask("/"))[1]["connection"] == "keep-alive"
            for index in range(PER_DOOR // 2):
                assert gate.enter(f"device {index}")
            async with _client(port) as coming:
                assert (await coming.ask("/"))[1]["connection"] == "close"
            gone = await other.over()
            writer.close()
            return gone

    assert asyncio.run(scenario())


def _paired_app(tmp_path: Path) -> tuple[LanApp, str]:
    """A home page behind the phones' door, one phone paired; its cookie."""

    class _Home:
        async def handle(self, _request: Request) -> Response:
            """Answer 200."""
            return Response(HTTPStatus.OK, b"home")

    book = PhoneBook(tmp_path)
    token = book.add("Android")
    assert token is not None
    links = AlbumLinkDoor(cast("AlbumShelf", None), b"<p>album</p>")
    lan = LanAccess(_ADDRESS, 8088, b"a" * 32, secure=True)
    app = LanApp(_Home(), lan, b"<p>phone</p>", phones=book, links=links)
    return app, f"Cookie: {COOKIE_NAME}={token}"


async def _statuses(
    app: LanApp, asked: Sequence[tuple[str, ...]], between: Callable[[], None]
) -> list[int]:
    """The statuses of requests on one connection, `between` run before the last."""
    async with _connected(Served(lan_handle(app.handle))) as client:
        found: list[int] = []
        for path, *headers in asked:
            if len(found) == len(asked) - 1:
                between()
            line = "\r\n".join((f"GET {path} HTTP/1.1", *headers, "", ""))
            client.writer.write(line.encode())
            found.append((await client.answer())[0])
        return found


def test_a_phone_forgotten_is_refused_at_its_next_request(tmp_path: Path) -> None:
    """The cookie is checked again on the same connection, never remembered."""
    app, cookie = _paired_app(tmp_path)
    book = app.phones
    assert book is not None
    page = ("/", f"Host: {_LAN_HOST}", cookie)

    def forget() -> None:
        assert book.forget(book.listed()[0].id)

    assert asyncio.run(_statuses(app, [page, page, page], forget)) == [200, 200, 401]


@pytest.mark.parametrize(
    ("then", "status"),
    [
        (("/", f"Host: {_LAN_HOST}"), 401),
        (("/", "Host: evil.example"), 403),
        (("/", f"Host: {_LAN_HOST}", "Origin: http://evil.example"), 403),
    ],
)
def test_each_request_proves_its_own_rights(
    tmp_path: Path, then: tuple[str, ...], status: int
) -> None:
    """After a paired request: no cookie, another host or origin is refused."""
    app, cookie = _paired_app(tmp_path)
    if status == 403:
        then = (*then, cookie)
    page = ("/", f"Host: {_LAN_HOST}", cookie)
    assert asyncio.run(_statuses(app, [page, then], lambda: None)) == [200, status]


def test_an_album_link_stopped_is_refused_at_its_next_request(tmp_path: Path) -> None:
    """The link is looked up again on the same connection."""
    app, _cookie = _paired_app(tmp_path)
    links = app.links
    assert links is not None
    page = (f"{LINK_PREFIX}{links.links.make(_ALBUM).token}", f"Host: {_LAN_HOST}")

    def stop() -> None:
        assert links.links.stop(_ALBUM)

    assert asyncio.run(_statuses(app, [page, page], stop)) == [200, 404]


def test_the_version_asked_is_each_requests_own(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """0701: `?v=` of a picture is not that of the request before it."""
    asked: list[str] = []
    monkeypatch.setattr(connection, "asked_from", asked.append)

    async def scenario() -> None:
        async with _connected(Served(_Seen().handle)) as client:
            await client.ask("/a?v=1")
            await client.ask("/b")

    asyncio.run(scenario())
    assert asked == ["v=1", ""]


def _free_port() -> int:
    async def probe() -> int:
        server = await asyncio.start_server(lambda _r, _w: None, _LOOPBACK, 0)
        async with server:
            return int(server.sockets[0].getsockname()[1])

    return asyncio.run(probe())


def test_the_servers_end_is_not_held_by_waiting_connections(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Both doors: idle and silent connections go at once, an answer begun is sent."""
    lan_port = _free_port()
    monkeypatch.setenv(LAN_DOOR_VARIABLE, str(lan_port))

    async def handle(request: Request) -> Response:
        if request.path == "/busy":
            await asyncio.sleep(0.2)
        return Response(HTTPStatus.OK, b"ok")

    async def scenario() -> tuple[float, dict[str, str]]:
        async with contextlib.AsyncExitStack() as stack:
            async with listening(handle, 0) as server:
                pc_port = server.sockets[0].getsockname()[1]
                for port in (pc_port, lan_port):
                    idle = await stack.enter_async_context(_client(port))
                    await idle.ask("/")
                    await stack.enter_async_context(_client(port))  # says nothing
                busy = await stack.enter_async_context(_client(pc_port))
                busy.writer.write(b"GET /busy HTTP/1.1\r\nHost: x\r\n\r\n")
                await asyncio.sleep(0.05)
                started = time.monotonic()
            took = time.monotonic() - started
            status, headers, body = await busy.answer()
            assert (status, body) == (200, b"ok")
            return took, headers

    took, headers = asyncio.run(asyncio.wait_for(scenario(), 20))
    assert took < 1
    assert headers["connection"] == "close"


def test_a_phone_asleep_does_not_hold_the_end_of_its_tls_connection(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """It never answers the end of TLS: cut after a second, not after asyncio's 30."""
    monkeypatch.setattr(kept, "_CLOSE_SECONDS", 0.2)
    assert certificates(tmp_path, _ADDRESS)
    trusted = ssl.create_default_context()
    trusted.check_hostname = False
    trusted.verify_mode = ssl.CERT_NONE
    waiting = KeptConnections()
    served = Served(_Seen().handle, kept=waiting)

    async def scenario() -> float:
        ended = asyncio.Event()

        async def serve(
            reader: asyncio.StreamReader, writer: asyncio.StreamWriter
        ) -> None:
            await serve_within(reader, writer, served)
            ended.set()

        server = await asyncio.start_server(
            serve, _LOOPBACK, 0, ssl=server_context(tmp_path)
        )
        async with server:
            port = server.sockets[0].getsockname()[1]
            reader, writer = await asyncio.open_connection(_LOOPBACK, port, ssl=trusted)
            assert (await _Client(reader, writer).ask("/"))[0] == 200
            cast("asyncio.ReadTransport", writer.transport).pause_reading()  # asleep
            started = time.monotonic()
            waiting.end()
            await ended.wait()
            took = time.monotonic() - started
            writer.transport.abort()
            return took

    assert asyncio.run(asyncio.wait_for(scenario(), 10)) < 2


def test_a_request_read_is_the_same_whether_its_first_byte_was_waited_for() -> None:
    """The byte that woke the connection is part of the request line."""

    async def read(first: bytes, rest: bytes) -> Request:
        reader = asyncio.StreamReader()
        reader.feed_data(rest)
        return await reading.read_request(reader, first=first)

    raw = b"POST /a?b=c HTTP/1.1\r\nHost: x\r\nContent-Length: 2\r\n\r\n{}"
    whole, split = asyncio.run(read(b"", raw)), asyncio.run(read(raw[:1], raw[1:]))
    assert whole == split == replace(whole, keep=True)
    assert json.loads(whole.body) == {}

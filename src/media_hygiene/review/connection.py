"""Serve a connection of a page's server: its requests, one after the other (0676).

Each page only says how it answers a request. The browser sends its next request on the
same connection: a phone pays one TLS handshake for a page of tiles, not one per tile.
Every request is read, authorised and answered as if it were alone: nothing is
remembered from the one before it (a phone forgotten is refused at its next request).
The connection is closed after `MAX_REQUESTS`, a refusal or an error (404 aside: a tile
without its picture), a request badly formed, or an answer sent short.
"""

from __future__ import annotations

import asyncio
import contextlib
import logging
from dataclasses import dataclass, field, replace
from http import HTTPStatus
from typing import TYPE_CHECKING, Final

from media_hygiene.i18n import _
from media_hygiene.review.http import BadRequestError, Response
from media_hygiene.review.kept import KeptConnections
from media_hygiene.review.packing import accepts_gzip
from media_hygiene.review.reading import HEAD_SECONDS, read_request
from media_hygiene.review.respond import KEEP_SECONDS, Sending, write_response
from media_hygiene.review.serving import json_response, peer_of, still_valid
from media_hygiene.review.slow_log import timed
from media_hygiene.review.versioned import asked_from

if TYPE_CHECKING:
    from collections.abc import Awaitable, Callable

    from media_hygiene.review.http import Request

    type Handle = Callable[[Request], Awaitable[Response]]

MAX_REQUESTS: Final = 200  # of one connection: no device holds its seat for ever
_DROPPED_CONNECTION: Final = (
    TimeoutError,
    asyncio.IncompleteReadError,
    ConnectionError,
)
_HEAD: Final = "HEAD"
_LOGGER: Final = logging.getLogger(__name__)


@dataclass(frozen=True, slots=True)
class Served:
    """How a door answers, the time a head may take, its connections kept open."""

    handle: Handle
    head_seconds: float = HEAD_SECONDS  # shorter on the home network's doors (0682)
    kept: KeptConnections = field(default_factory=KeptConnections)


async def serve_connection(
    reader: asyncio.StreamReader, writer: asyncio.StreamWriter, handle: Handle
) -> None:
    """Serve one connection: its requests, in order.

    Args:
        reader: What the browser sends.
        writer: Where to answer.
        handle: Answers a well-formed request.
    """
    await serve_within(reader, writer, Served(handle))


async def serve_within(
    reader: asyncio.StreamReader, writer: asyncio.StreamWriter, served: Served
) -> None:
    """Serve one connection as `served` says.

    Args:
        reader: What the browser sends.
        writer: Where to answer.
        served: Answers a well-formed request, within its time.
    """
    try:
        served.kept.make_room(peer_of(writer))
        await _Turns(reader, writer, served).run()
    except _DROPPED_CONNECTION:
        pass  # the browser went away: nothing to answer
    finally:
        writer.close()
        with contextlib.suppress(OSError):  # TLS ended without the device, too
            await writer.wait_closed()


@dataclass(frozen=True, slots=True)
class _Turns:
    """The requests of one connection."""

    reader: asyncio.StreamReader
    writer: asyncio.StreamWriter
    served: Served

    async def run(self) -> None:
        """Answer each request, until one of them closes the connection."""
        kept, head = self.served.kept, self.served.head_seconds
        clock = asyncio.get_running_loop().time
        opened = clock()
        first = await kept.first_byte(self.reader, self.writer, head)
        head_left = head - (clock() - opened)  # silent, then slow: one time for both
        for left in reversed(range(MAX_REQUESTS)):
            if not first or not await self._one(first, head_left, last=not left):
                return
            head_left = head
            first = await kept.first_byte(self.reader, self.writer, KEEP_SECONDS)

    async def _one(self, first: bytes, head_seconds: float, *, last: bool) -> bool:
        """Read a request and answer it.

        Args:
            first: Its first byte.
            head_seconds: The time left to send its head.
            last: Close the connection after it, whatever the browser asks.

        Returns:
            True when the connection may serve another one.
        """
        address = peer_of(self.writer)
        try:
            read = await read_request(self.reader, head_seconds, first)
            request = replace(read, peer=address)
            asked_from(request.query)
        except BadRequestError as exc:
            await write_response(self.writer, Response(exc.status))
            return False
        response = still_valid(request) or await _answered(request, self.served.handle)
        keep = (
            request.keep
            and not last
            and _worth_keeping(response.status)
            and self.served.kept.may_keep(address)
        )
        sending = Sending(keep, request.method == _HEAD, accepts_gzip(request))
        return await write_response(self.writer, response, sending)


def _worth_keeping(status: HTTPStatus) -> bool:
    """Tell whether a connection is kept after such an answer.

    Args:
        status: The answer's.

    Returns:
        False after a refusal (a device not paired holds no seat) or an error.
    """
    return status < HTTPStatus.BAD_REQUEST or status is HTTPStatus.NOT_FOUND


async def _answered(request: Request, handle: Handle) -> Response:
    """Answer a request; an unexpected error is logged with its trace, then said.

    Unanswered, the page said it was not running any more (a move, 2026-11-02).

    Args:
        request: The request.
        handle: Answers it.

    Returns:
        The answer; 500 with the sentence to show after an unexpected error.
    """
    try:
        return await timed(f"{request.method} {request.path}", handle(request))
    except Exception as exc:  # pylint: disable=broad-exception-caught  # logged, answered
        _LOGGER.exception("%s %s", request.method, request.path)
        said = _(
            "mh met an unexpected error ({reason}): what it did before stays done."
            " Its window shows the details."
        )
        return json_response(
            HTTPStatus.INTERNAL_SERVER_ERROR,
            {"error": said.format(reason=f"{type(exc).__name__}: {exc}")},
        )

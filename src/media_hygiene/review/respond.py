"""Send a response: its head, then its body, or a part of a file in chunks.

The next answer starts where this one ends (0676): `Content-Length` is exact, and the
connection is closed after a file that shrank. A long part of a file (a video, a zip)
closes it too: a handshake is nothing beside it, and a player reads it at its own pace.

A video is never read whole: the browser asks for it piece by piece (`Range`), and
each piece is read and sent a chunk at a time, waiting for the browser to take it.

A picture is named by a number valid in this run only: `/face/3.jpg` is another face
once the command runs again, on the same port. So the browser keeps it but asks again
each time (`no-cache`), and `RUN_TAG`, drawn anew at each run, says whether its copy is
still this run's (304, nothing rendered) or an older run's (rendered again). A picture
named after its file's version (`search/stable_pictures`, 0673) is kept for good: a
year (`IMMUTABLE_S`) and `immutable`, never asked again.
"""

from __future__ import annotations

import asyncio
import secrets
from dataclasses import dataclass
from http import HTTPStatus
from typing import TYPE_CHECKING, Final

from media_hygiene.review.dev_reload import TEMPLATES_HEADER, templates_tag
from media_hygiene.review.http import HEADER_ENCODING
from media_hygiene.review.nonce import sealed

if TYPE_CHECKING:
    from media_hygiene.review.http import FilePart, Response

CHUNK: Final = 256 * 1024
KEEP_SECONDS: Final = 15.0  # a connection waits that long for the next request (0676)
_TOLD_SECONDS: Final = int(KEEP_SECONDS) - 1  # the browser gives it up first
_NO_BODY: Final = frozenset({HTTPStatus.NO_CONTENT, HTTPStatus.NOT_MODIFIED})
_RUN: Final = secrets.token_hex(8)  # drawn anew at each run of the server
RUN_TAG: Final = f'"{_RUN}"'  # the ETag of every cacheable answer
# On every answer: a tab waiting for the next page reloads once this changes (0354). The
# next server may answer 0.5 s after this one ended (measured on Windows), before any
# poll saw it gone. Read by `home_link.html.j2`, `home_run.js.j2`, `apply_now.html.j2`.
RUN_HEADER: Final = "X-Media-Hygiene-Run"
# A `max_age` this long: the answer never changes under its name (0673).
IMMUTABLE_S: Final = 365 * 24 * 60 * 60


@dataclass(frozen=True, slots=True)
class Sending:
    """How an answer is sent: the connection kept after it, its head alone (`HEAD`)."""

    keep: bool = False
    head_only: bool = False


_CLOSED: Final = Sending()


async def write_response(
    writer: asyncio.StreamWriter, response: Response, sending: Sending = _CLOSED
) -> bool:
    """Send a response; the connection is closed by the caller.

    Args:
        writer: The connection.
        response: What to send.
        sending: Whether the connection may be kept, whether the body is left out.

    Returns:
        True when the connection may serve another request: the browser was told so,
        and every byte announced was sent.
    """
    status = response.status
    cache = (
        (f"private, max-age={response.max_age}{_immutable(response.max_age)}",)
        if response.max_age
        else ("private, no-cache", f"ETag: {RUN_TAG}")
        if response.cacheable
        else ("no-store",)
    )
    part = response.part
    body, policy = sealed(response)
    length = len(body) if part is None else part.length
    keep = sending.keep and (part is None or length <= CHUNK)
    head = (
        f"HTTP/1.1 {status.value} {status.phrase}",
        f"Content-Type: {response.content_type}",
        *(() if status in _NO_BODY else (f"Content-Length: {length}",)),
        f"Cache-Control: {cache[0]}",
        *cache[1:],
        *_connection_head(keep=keep),
        f"{RUN_HEADER}: {_RUN}",
        *_templates_line(),
        "X-Content-Type-Options: nosniff",
        f"Referrer-Policy: {response.referrer}",
        f"Content-Security-Policy: {policy}",
        *_range_head(status, part),
        *response.headers,
    )
    writer.write(("\r\n".join(head) + "\r\n\r\n").encode(HEADER_ENCODING))
    bodiless = sending.head_only or status in _NO_BODY
    if not bodiless:
        writer.write(body)
    await writer.drain()
    if bodiless or part is None:
        return keep
    return await _send_part(writer, part) and keep


def _connection_head(*, keep: bool) -> tuple[str, ...]:
    """The header lines saying what becomes of the connection.

    Args:
        keep: It waits for another request.

    Returns:
        `Connection`, and how long it waits.
    """
    if not keep:
        return ("Connection: close",)
    return "Connection: keep-alive", f"Keep-Alive: timeout={_TOLD_SECONDS}"


def _templates_line() -> tuple[str, ...]:
    """The developer's templates tag (0771), none in the shipped image.

    Returns:
        The header line, or nothing.
    """
    tag = templates_tag()
    return (f"{TEMPLATES_HEADER}: {tag}",) if tag else ()


def _immutable(max_age: int) -> str:
    """The `immutable` of an answer kept for good.

    Args:
        max_age: Its `max_age`, in seconds.

    Returns:
        `, immutable`, or nothing for an answer kept a while only.
    """
    return ", immutable" if max_age >= IMMUTABLE_S else ""


def _range_head(status: HTTPStatus, part: FilePart | None) -> tuple[str, ...]:
    """The header lines of a file sent by parts.

    Args:
        status: 200 (whole), 206 (a part) or 416 (a part beyond the end).
        part: The part, or None for any other response.

    Returns:
        `Accept-Ranges`, and `Content-Range` for 206 and 416.
    """
    if part is None:
        return ()
    accept = "Accept-Ranges: bytes"
    if status is HTTPStatus.PARTIAL_CONTENT:
        last = part.start + part.length - 1
        return accept, f"Content-Range: bytes {part.start}-{last}/{part.size}"
    if status is HTTPStatus.REQUESTED_RANGE_NOT_SATISFIABLE:
        return accept, f"Content-Range: bytes */{part.size}"
    return (accept,)


async def _send_part(writer: asyncio.StreamWriter, part: FilePart) -> bool:
    """Read the part a chunk at a time, in a thread, and send each chunk.

    A file that vanished or shrank since its size was read ends the body early: the
    browser sees a short answer, and the connection is closed.

    Args:
        writer: The connection.
        part: What to send.

    Returns:
        True when the whole part was sent.
    """
    if not part.length:
        return True
    try:
        source = await asyncio.to_thread(part.path.open, "rb")
    except OSError:
        return False
    with source:
        await asyncio.to_thread(source.seek, part.start)
        left = part.length
        while left > 0:
            try:
                chunk = await asyncio.to_thread(source.read, min(CHUNK, left))
            except OSError:
                return False
            if not chunk:
                return False
            writer.write(chunk)
            await writer.drain()
            left -= len(chunk)
    return True

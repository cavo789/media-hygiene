"""Read one request of a connection that may carry several (0676).

Where a request ends is where the next one starts, so its framing is read strictly: a
body announced twice, by parts or by a number that is not one, a header whose name holds
a space, are refused, and the connection is closed (`connection`): what follows on it
would be read as another request.
"""

from __future__ import annotations

import asyncio
from http import HTTPStatus
from typing import TYPE_CHECKING, Final

from media_hygiene.review.http import HEADER_ENCODING, BadRequestError, Request

if TYPE_CHECKING:
    from collections.abc import Mapping

HEAD_SECONDS: Final = 30.0  # to send the request line and headers, on the PC's door
_BODY_SECONDS: Final = 30.0
_MAX_BODY: Final = 64 * 1024
_MAX_HEADERS: Final = 64
_HTTP_1: Final = "HTTP/1."
_HTTP_1_0: Final = "HTTP/1.0"
_HTTP_1_1: Final = "HTTP/1.1"
_REQUEST_LINE_PARTS: Final = 3  # method, target, version
_CONNECTION: Final = "connection"
_ONCE: Final = frozenset({"host", "content-length"})  # twice: which one is meant?


async def read_request(
    reader: asyncio.StreamReader,
    head_seconds: float = HEAD_SECONDS,
    first: bytes = b"",
) -> Request:
    """Read one request: its head within `head_seconds`, its body within 30 s.

    Args:
        reader: The connection.
        head_seconds: To send the request line and headers (shorter on the LAN, 0682).
        first: What was already read of the request line, waiting for it.

    Returns:
        The request.

    Raises:
        BadRequestError: A malformed, oversized or unsupported request.
        TimeoutError: The browser sent nothing for too long.
        IncompleteReadError: The connection closed in the middle of the request.
    """
    async with asyncio.timeout(head_seconds):
        try:
            line = first + await _read_line(reader)
            if not line.strip():  # an old browser's blank line after a body
                line = await _read_line(reader)
            parts = line.decode(HEADER_ENCODING).split()
            if len(parts) != _REQUEST_LINE_PARTS or not parts[2].startswith(_HTTP_1):
                raise BadRequestError(HTTPStatus.BAD_REQUEST)
            headers = await _read_headers(reader)
        except ValueError as exc:  # a line longer than the reader's limit
            raise BadRequestError(HTTPStatus.REQUEST_HEADER_FIELDS_TOO_LARGE) from exc
    async with asyncio.timeout(_BODY_SECONDS):
        body = await _read_body(reader, headers)
    path, _mark, query = parts[1].partition("?")
    keep = _asks_to_keep(parts[2], headers)
    return Request(parts[0], path, headers, body, query=query, keep=keep)


def _asks_to_keep(version: str, headers: Mapping[str, str]) -> bool:
    """Tell whether the browser means to send another request on the connection.

    Args:
        version: The request's HTTP version.
        headers: Its headers.

    Returns:
        HTTP/1.1: yes unless it says `close`; HTTP/1.0: only when it asks for it.
    """
    options = {o.strip().lower() for o in headers.get(_CONNECTION, "").split(",")}
    if "close" in options:
        return False
    return version == _HTTP_1_1 or (version == _HTTP_1_0 and "keep-alive" in options)


async def _read_line(reader: asyncio.StreamReader) -> bytes:
    """Read a line of the head, whole.

    Args:
        reader: The connection.

    Returns:
        The line and its end.

    Raises:
        IncompleteReadError: The connection closed before its end: a head cut short is
            never taken for a whole one.
    """
    line = await reader.readline()
    if not line.endswith(b"\n"):
        raise asyncio.IncompleteReadError(line, None)
    return line


async def _read_headers(reader: asyncio.StreamReader) -> dict[str, str]:
    """Read the header lines, up to the blank line.

    Args:
        reader: The connection.

    Returns:
        The headers, names in lower case.

    Raises:
        BadRequestError: A line without a name and a colon, a name holding a space, one
            of `_ONCE` given twice, or too many headers.
    """
    headers: dict[str, str] = {}
    for _line in range(_MAX_HEADERS):
        line = (await _read_line(reader)).decode(HEADER_ENCODING).rstrip("\r\n")
        if not line:
            return headers
        given, colon, value = line.partition(":")
        name = given.lower()
        if not colon or not name or name.split() != [name]:
            raise BadRequestError(HTTPStatus.BAD_REQUEST)
        if name in _ONCE and name in headers:
            raise BadRequestError(HTTPStatus.BAD_REQUEST)
        if name == _CONNECTION and name in headers:
            value = f"{headers[name]},{value}"
        headers[name] = value.strip()
    raise BadRequestError(HTTPStatus.REQUEST_HEADER_FIELDS_TOO_LARGE)


async def _read_body(reader: asyncio.StreamReader, headers: Mapping[str, str]) -> bytes:
    """Read the body announced by `Content-Length`.

    Args:
        reader: The connection.
        headers: The request headers.

    Returns:
        The body (empty without `Content-Length`).

    Raises:
        BadRequestError: A chunked, oversized or wrongly announced body.
    """
    if "transfer-encoding" in headers:
        raise BadRequestError(HTTPStatus.NOT_IMPLEMENTED)
    length = headers.get("content-length", "0")
    if not (length.isascii() and length.isdigit()):
        raise BadRequestError(HTTPStatus.BAD_REQUEST)
    if len(length) > len(str(_MAX_BODY)) or int(length) > _MAX_BODY:
        raise BadRequestError(HTTPStatus.REQUEST_ENTITY_TOO_LARGE)
    return await reader.readexactly(int(length))

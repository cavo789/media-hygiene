"""What every page's answers share: JSON, a copy still valid, a refused `POST`.

The connection itself is served by `connection`.
"""

from __future__ import annotations

import json
from http import HTTPStatus
from typing import TYPE_CHECKING

from media_hygiene.review.http import ContentType, Response
from media_hygiene.review.respond import RUN_TAG

if TYPE_CHECKING:
    import asyncio

    from media_hygiene.review.http import Request


def peer_of(writer: asyncio.StreamWriter) -> str:
    """The address of the device at the other end, from the socket itself (0681).

    Args:
        writer: The connection.

    Returns:
        E.g. `192.168.1.37`; empty when the socket does not say.
    """
    peer = writer.get_extra_info("peername")
    return str(peer[0]) if isinstance(peer, tuple) and peer else ""


def still_valid(request: Request) -> Response | None:
    """Answer 304 when the browser holds a copy made by this run.

    Only cacheable answers carry `RUN_TAG`, so only their copies are asked about;
    a part of a video (`Range`) is always sent.

    Args:
        request: The request.

    Returns:
        304, or None to answer the request.
    """
    headers = request.headers
    if headers.get("if-none-match") != RUN_TAG or "range" in headers:
        return None
    return Response(HTTPStatus.NOT_MODIFIED, cacheable=True)


def json_response(status: HTTPStatus, value: dict[str, object]) -> Response:
    """Answer with a JSON object.

    Args:
        status: The status.
        value: The object.

    Returns:
        The response.
    """
    return Response(status, json.dumps(value).encode(), ContentType.JSON)


def refused_post(request: Request) -> Response | None:
    """Refuse a POST that is not JSON from the page itself.

    A page of another site cannot send JSON without the browser asking first, and
    its `Origin` names it.

    Args:
        request: The request.

    Returns:
        415 without a JSON body, 403 from another origin, None when acceptable.
    """
    headers = request.headers
    if not headers.get("content-type", "").startswith(ContentType.JSON):
        return Response(HTTPStatus.UNSUPPORTED_MEDIA_TYPE)
    origin = headers.get("origin")
    if origin is not None and origin != f"http://{headers.get('host')}":
        return Response(HTTPStatus.FORBIDDEN)
    return None


def refused_write(request: Request) -> Response | None:
    """`refused_post`, for a route that also answers another method.

    Args:
        request: The request.

    Returns:
        405 for a method other than `POST`, else what `refused_post` says.
    """
    if request.method != "POST":
        return Response(HTTPStatus.METHOD_NOT_ALLOWED)
    return refused_post(request)

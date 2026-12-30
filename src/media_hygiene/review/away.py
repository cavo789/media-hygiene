"""A file whose folder cannot be read now, on every page: said, never a frozen tile.

A disk not plugged in or a NAS silent (`services/whereabouts`, asked by `review/reach`):
the tile is a picture saying so (`away_tile`), the original opened in its tab a page
saying so (`away_page`), and the large view asks `GET /api/away?path=` for the line to
show beside the preview kept (0787, 0789).
"""

from __future__ import annotations

from html import escape
from http import HTTPStatus
from typing import TYPE_CHECKING, Final
from urllib.parse import parse_qs

from media_hygiene.i18n import _
from media_hygiene.i18n.templates import translated_environment
from media_hygiene.review.http import ContentType, Response
from media_hygiene.review.reach import away_host
from media_hygiene.review.serving import json_response
from media_hygiene.services.whereabouts import AwayKind, away_note

if TYPE_CHECKING:
    from media_hygiene.review.http import Request
    from media_hygiene.services.whereabouts import AwayFolder

AWAY_PATH: Final = "/api/away"
PAGE_TEMPLATE: Final = "away.html.j2"
_TILE: Final = (
    '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 320 240">'
    '<rect width="320" height="240" fill="#e8e6f0"/>'
    '<text x="160" y="104" font-size="44" text-anchor="middle">{icon}</text>'
    '<text x="160" y="152" font-size="20" font-family="sans-serif" fill="#2b2547"'
    ' text-anchor="middle">{text}</text></svg>'
)


def why_away(folder: AwayFolder) -> str:
    """The line a page says of a file it cannot open.

    Args:
        folder: Its folder.

    Returns:
        One sentence, translated.
    """
    text = (
        _("{folder}: the NAS does not answer (asleep, or powered off?).")
        if folder.kind is AwayKind.NAS
        else _("{folder} is not plugged in.")
    )
    return text.format(folder=folder.host)


def away_tile(folder: AwayFolder) -> Response:
    """The picture of a file that has no kept preview, and cannot be read.

    Args:
        folder: Its folder.

    Returns:
        A small drawing saying why, asked again each time.
    """
    icon = "💤" if folder.kind is AwayKind.NAS else "🔌"
    drawn = _TILE.format(icon=icon, text=escape(away_note(folder.kind)))
    return Response(HTTPStatus.OK, drawn.encode(), ContentType.SVG)


def away_page(folder: AwayFolder) -> Response:
    """The page of an original that cannot be read, opened in its own tab.

    Args:
        folder: Its folder.

    Returns:
        A short page saying why and what to do.
    """
    # The frame knows every page, the library's too, which serves its originals here.
    from media_hygiene.review.page_header import (  # noqa: PLC0415  # pylint: disable=import-outside-toplevel,cyclic-import
        headed_page,
    )

    environment = translated_environment("media_hygiene.review", escaped=("html", "j2"))
    values = {"why": why_away(folder), "nas": folder.kind is AwayKind.NAS}
    page = headed_page(environment, PAGE_TEMPLATE, values)
    return Response(HTTPStatus.SERVICE_UNAVAILABLE, page, ContentType.HTML)


async def away_response(request: Request) -> Response:
    """Answer `GET /api/away?path=<host path>`, for the large view.

    Args:
        request: The request.

    Returns:
        `{"why": …}`, empty for a file that can be read; 405 for a `POST`.
    """
    if request.method != "GET":
        return Response(HTTPStatus.METHOD_NOT_ALLOWED)
    host = "".join(parse_qs(request.query).get("path", [])[:1])
    folder = await away_host(host)
    return json_response(HTTPStatus.OK, {"why": why_away(folder) if folder else ""})

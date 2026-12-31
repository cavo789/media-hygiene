"""A request and a response of the pages' server, read by `reading`, sent by `respond`.

GET, small POST. The PC's: by its door (`doors`, 0384), a loopback host (no rebinding).
"""

from __future__ import annotations

import ipaddress
from dataclasses import dataclass
from enum import StrEnum
from typing import TYPE_CHECKING, Final

from media_hygiene.review.doors import Door
from media_hygiene.review.nonce import REVIEW_POLICY

if TYPE_CHECKING:
    from collections.abc import Mapping
    from http import HTTPStatus
    from pathlib import Path

HEADER_ENCODING: Final = "latin-1"
NO_REFERRER: Final = "no-referrer"


class ContentType(StrEnum):
    """Media types the review server answers with."""

    HTML = "text/html; charset=utf-8"
    JSON = "application/json"
    JPEG = "image/jpeg"
    PNG = "image/png"
    GIF = "image/gif"
    WEBP = "image/webp"
    SVG = "image/svg+xml"  # drawn by the server: a file that cannot be read (0789)
    BINARY = "application/octet-stream"  # a file the browser cannot show: downloaded
    TEXT = "text/plain; charset=utf-8"
    JAVASCRIPT = "text/javascript; charset=utf-8"
    CSS = "text/css; charset=utf-8"
    WOFF2 = "font/woff2"
    MP4 = "video/mp4"
    QUICKTIME = "video/quicktime"
    MATROSKA = "video/x-matroska"
    THREE_GPP = "video/3gpp"
    THREE_GPP2 = "video/3gpp2"
    WEBM = "video/webm"
    CA_CERT = "application/x-x509-ca-cert"  # a phone offers to install it (0430)
    CA_PROFILE = "application/x-apple-aspen-config"  # the same on an iPhone (0735)
    MANIFEST = "application/manifest+json"  # the home page as an app (0432)


@dataclass(frozen=True, slots=True)
class FilePart:
    """Bytes of a file sent in chunks, never read whole: `length` from `start`."""

    path: Path
    start: int
    length: int
    size: int  # of the whole file, for `Content-Range`


@dataclass(frozen=True, slots=True)
class Request:  # pylint: disable=too-many-instance-attributes
    """A request: method, path without its query, headers (lower-case names), body."""

    method: str
    path: str
    headers: Mapping[str, str]
    body: bytes = b""
    door: Door = Door.PC  # the socket it came in by, never a header (0384)
    query: str = ""  # what follows the `?`, for a redirect that keeps it (0617)
    peer: str = ""  # the device's address, from the socket, never a header (0681)
    keep: bool = False  # the connection may serve another request after it (0676)


@dataclass(frozen=True, slots=True)
class Response:  # pylint: disable=too-many-instance-attributes
    """A response: `cacheable` never changes for its path; CSP and Referrer-Policy."""

    status: HTTPStatus
    body: bytes = b""
    content_type: ContentType = ContentType.TEXT
    cacheable: bool = False
    policy: str = REVIEW_POLICY
    referrer: str = NO_REFERRER
    part: FilePart | None = None  # sent after the head, instead of `body`
    max_age: int = 0  # seconds the browser keeps it without asking (`/assets/`)
    headers: tuple[str, ...] = ()  # more header lines: `Location`, `Set-Cookie` (0269)
    secret: bool = False  # holds a code or a link: never compressed (`packing`, 0672)


class BadRequestError(Exception):
    """The request cannot be served; `status` says why."""

    def __init__(self, status: HTTPStatus) -> None:
        """Remember the status to answer with.

        Args:
            status: The error status.
        """
        super().__init__(status.phrase)
        self.status = status


def is_local(request: Request) -> bool:
    """Tell whether the request came in by the PC's door and names a loopback host.

    Args:
        request: The request.

    Returns:
        True for `localhost`, `127.0.0.1`, `[::1]`, any port; never by the LAN door.
    """
    host = request.headers.get("host", "")
    name = host[1:].partition("]")[0] if host.startswith("[") else host.split(":")[0]
    if request.door is not Door.PC or name == "localhost":
        return request.door is Door.PC
    try:
        return ipaddress.ip_address(name).is_loopback
    except ValueError:
        return False

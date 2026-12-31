"""The plain HTTP door beside the HTTPS one: the authority a phone installs (0430).

A phone that does not trust the PC's authority yet cannot open the HTTPS page. This
door, published on `LAN_CA_PORT`, serves only the steps to install it, `ca.crt` and the
same certificate as an iPhone's profile (0735), never a key; every other address goes on
to the HTTPS page. Under the slideshow it serves the TV's pages instead
(`slideshow/tv_door`), the steps at `PHONE_STEPS`.
"""

from __future__ import annotations

from dataclasses import dataclass
from http import HTTPStatus
from typing import TYPE_CHECKING, Final

from media_hygiene.i18n.templates import translated_environment
from media_hygiene.review.doors import LAN_CA_PORT
from media_hygiene.review.http import ContentType, Response
from media_hygiene.review.lan_authority import active_authority
from media_hygiene.review.lan_name import reachable_name, vouched_name
from media_hygiene.review.lan_profile import profile

if TYPE_CHECKING:
    from collections.abc import Awaitable, Callable
    from pathlib import Path

    from media_hygiene.review.http import Request

CA_DOWNLOAD: Final = "/media-hygiene-ca.crt"
PROFILE_DOWNLOAD: Final = "/media-hygiene-ca.mobileconfig"  # an iPhone (0735)
_STEPS_PATH: Final = "/"
PHONE_STEPS: Final = "/phone"  # the steps, when `/` is the TV's (slideshow)
_PACKAGE: Final = "media_hygiene.review"
_TEMPLATE: Final = "lan_ca.html.j2"


@dataclass(frozen=True, slots=True)
class CaDoor:
    """The steps, the authority, and the way on to the HTTPS page."""

    folder: Path  # the `/lan` folder
    secure_origin: str  # e.g. `https://192.168.1.20:8088`
    screen: Callable[[Request], Awaitable[Response]] | None = None  # the TV's pages

    async def handle(self, request: Request) -> Response:
        """Answer a phone on the plain HTTP door.

        Args:
            request: The request.

        Returns:
            The steps, the authority, the TV's pages, or 303 to the same address in
            HTTPS.
        """
        if request.method != "GET":
            return Response(HTTPStatus.METHOD_NOT_ALLOWED)
        if request.path in {CA_DOWNLOAD, PROFILE_DOWNLOAD}:
            return _authority(self.folder, request.path)
        origin = self._origin(request)
        if self.screen is not None:  # the slideshow: every other path is the TV's
            if request.path == PHONE_STEPS:
                return steps_page(self.folder, origin)
            return await self.screen(request)
        if request.path == _STEPS_PATH:
            return steps_page(self.folder, origin)
        location = f"Location: {origin}{request.path}"
        return Response(HTTPStatus.SEE_OTHER, headers=(location,))

    def _origin(self, request: Request) -> str:
        """The HTTPS page, by the name the phone came by when it can answer to it.

        Args:
            request: The phone's request.

        Returns:
            `https://<pc>.local:<port>` for a phone that asked for that name, which the
            authority vouches for (0735); else the page at the PC's address.
        """
        name = reachable_name()
        if not name or request.headers.get("host", "") != f"{name}:{LAN_CA_PORT}":
            return self.secure_origin
        authority = active_authority(self.folder)
        if authority is None or not vouched_name(authority):
            return self.secure_origin
        return f"https://{name}:{self.secure_origin.rpartition(':')[2]}"


def _authority(folder: Path, path: str) -> Response:
    """What a phone installs.

    Args:
        folder: The `/lan` folder.
        path: `CA_DOWNLOAD`, or `PROFILE_DOWNLOAD` for an iPhone.

    Returns:
        The certificate of the authority in use; 404 without one.
    """
    authority = active_authority(folder)
    if authority is None:
        return Response(HTTPStatus.NOT_FOUND)
    if path == PROFILE_DOWNLOAD:
        return Response(HTTPStatus.OK, profile(authority), ContentType.CA_PROFILE)
    body = authority.ca_cert.read_bytes()
    return Response(HTTPStatus.OK, body, ContentType.CA_CERT)


def steps_page(folder: Path, secure_origin: str) -> Response:
    """The steps to install the authority on Android and on an iPhone.

    Args:
        folder: The `/lan` folder: what its authority may vouch for, and until when.
        secure_origin: The HTTPS page to go on to once it is installed.

    Returns:
        The page.
    """
    template = translated_environment(_PACKAGE, escaped=("html", "j2")).get_template(
        _TEMPLATE
    )
    authority = active_authority(folder)
    page = template.render(
        download=CA_DOWNLOAD,
        profile=PROFILE_DOWNLOAD,
        secure=f"{secure_origin}/",
        limited=authority is not None and authority.limited,
        ends="" if authority is None else authority.ends().date().isoformat(),
    )
    return Response(HTTPStatus.OK, page.encode(), ContentType.HTML)

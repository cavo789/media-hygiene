"""The home page's door to the home network: pairing, then what a phone may do (0269).

In front of the home page under `mh --lan`. A request of the PC's door goes through as
before, plus `GET /api/lan` (the code and its QR code for the PC's page). A request of
the home network's door (`doors`, 0384: never passed on as the PC's, whatever its
`Host`) must name the PC's address on the home network, then:

- `GET /pair/<code>`: the right code sets the phone's cookie and opens the home page;
  wrong ones make that device wait, and `MAX_FAILURES` of the run close the
  pairing until the PC's card opens it again with a new code (0681);
- without the cookie, every `GET` gets the pairing page, anything else 403;
- with it, only what `lan_paths` lists: the reads (the page, its state, the reports,
  the theme, the docs, the albums, search and browse and their files, 0297, 0360), the
  audit's progress, a search or a folder listed, and a change of an album (0295): none
  changes a photo; never an audit started (0427). A step or a stop stay the PC's: 403,
  said on each step's button (decided 2026-10-21), but an album saved on the PC
  shown on the TV (`lan_show`, 0444). What passes goes on as the PC's,
  `Origin` checked. A device paired by the guests' code gets `album_guest_door` (0684).
"""

from __future__ import annotations

from dataclasses import dataclass, field
from http import HTTPStatus
from typing import TYPE_CHECKING

from media_hygiene.i18n import _
from media_hygiene.i18n.live import Page, page_of
from media_hygiene.review.app_shell import shell_response
from media_hygiene.review.doors import Door
from media_hygiene.review.http import ContentType, Request, Response
from media_hygiene.review.lan import COOKIE_NAME, PAIR_PREFIX, cookies
from media_hygiene.review.lan_guest import code_role, run_role
from media_hygiene.review.lan_pairing import Pairing, pair_page
from media_hygiene.review.lan_paths import phone_marked, phone_may
from media_hygiene.review.lan_pc import pc_answer
from media_hygiene.review.lan_phone_model import GUEST
from media_hygiene.review.lan_phones_api import for_good
from media_hygiene.review.lan_show import phone_step
from media_hygiene.review.local_app import PAGE_PATH
from media_hygiene.review.page_files import page_file_response
from media_hygiene.review.serving import json_response
from media_hygiene.review.shared_routes import asset_or_page
from media_hygiene.review.step_watch import STEP_PATH
from media_hygiene.services.reviewing import HOST_LOOPBACK
from media_hygiene.share import album_page as albums
from media_hygiene.share.album_link_door import LINK_PREFIX

if TYPE_CHECKING:
    from media_hygiene.review.ending import Handling
    from media_hygiene.review.lan import LanAccess
    from media_hygiene.review.lan_phone_model import Role
    from media_hygiene.review.lan_phones import PhoneBook
    from media_hygiene.share.album_guest_door import AlbumGuestDoor
    from media_hygiene.share.album_link_door import AlbumLinkDoor

_GET, _POST = "GET", "POST"


@dataclass(frozen=True, slots=True)
class LanApp:  # pylint: disable=too-many-instance-attributes  # one per door
    """The home page, and what a phone paired on the home network may ask of it."""

    home: Handling
    lan: LanAccess
    phone_page: Page  # the home page drawn for a phone: steps said to run on the PC
    pairing: Pairing = field(default_factory=lambda: Pairing(guests=True))
    phones: PhoneBook | None = None  # under HTTPS: phones paired for good (0431)
    originals: bool = False  # `[review] lan_phone_originals` (0427)
    links: AlbumLinkDoor | None = None  # one album by a 24 h link, unpaired (0462)
    guests: AlbumGuestDoor | None = None  # a guest's device: its albums only (0684)

    async def handle(self, request: Request) -> Response:
        """Let the loopback through; pair, filter and pass on a phone's requests.

        Args:
            request: The request.

        Returns:
            The response.
        """
        if request.door is Door.PC:  # the loopback publish: refused there if not local
            return await self._pc(request)
        if not self.lan.names_me(request):  # whatever `Host` it forged (0384)
            return Response(HTTPStatus.FORBIDDEN)
        if self.links is not None and request.path.startswith(LINK_PREFIX):
            return await self.links.answer(request)  # before pairing: the token is all
        answer = self._public(request)  # the pairing, the app's shell (0432)
        if answer is not None:
            return answer
        role = self._role(request)
        if role == GUEST:  # the guests' albums, 404 anywhere else (0684)
            no_door = Response(HTTPStatus.NOT_FOUND)
            return await self.guests.answer(request) if self.guests else no_door
        return await self._paired(request) if role else self._unpaired(request)

    def _unpaired(self, request: Request) -> Response:
        """Refuse a phone not paired: the pairing page for a `GET`, 403 otherwise.

        Args:
            request: A request of the home network's door.

        Returns:
            The refusal.
        """
        if request.method == _GET:
            return pair_page(HTTPStatus.UNAUTHORIZED, closed=self.pairing.closed)
        return Response(HTTPStatus.FORBIDDEN)

    async def _pc(self, request: Request) -> Response:
        """Answer the PC: the card, its paired phones, or the home page.

        Args:
            request: A request of the PC's door.

        Returns:
            The response.
        """
        return await pc_answer(self, request)

    def _public(self, request: Request) -> Response | None:
        """Answer what needs no pairing: the code, the app's shell, the pages' files.

        Args:
            request: A request of the home network's door.

        Returns:
            The response; None for anything else.
        """
        if request.method != _GET:
            return None
        if request.path.startswith(PAIR_PREFIX):
            return self._pair(request)
        # Nothing private: an album's link opens a page before any pairing (0672).
        return page_file_response(request.path) or shell_response(request.path)

    def _pair(self, request: Request) -> Response:
        """Check the code; the right one pairs the phone, for good under HTTPS.

        Args:
            request: `GET /pair/<code>`.

        Returns:
            303 to the page with the cookie; the pairing page otherwise.
        """
        typed = request.path.removeprefix(PAIR_PREFIX)
        role = code_role(self.pairing.access(self.lan), typed)
        book = self.phones
        if book is not None and role == GUEST:
            book = book.guests()  # kept with `role = "guest"` (0684)
        return for_good(self.pairing.check(self.lan, request), book, request)

    def _role(self, request: Request) -> Role | None:
        """The role of the device's cookie: this run's, or one paired for good.

        Args:
            request: The request.

        Returns:
            `family` or `guest`; None for a device not paired, or forgotten.
        """
        role = run_role(self.lan, request)
        if role is not None:
            return role
        token = cookies(request.headers).get(COOKIE_NAME, "")
        phone = None if self.phones is None else self.phones.holder(token)
        if phone is not None and self.phones is not None and self.phones.activity:
            self.phones.activity.saw(phone, request)  # last seen, counts (0683)
        return None if phone is None else phone.role

    async def _paired(self, request: Request) -> Response:
        """Answer a paired phone: the reads, the audit, the albums, as from the PC.

        Args:
            request: The request.

        Returns:
            The response; 403 for a step, Quit, or another site's request.
        """
        path = request.path
        origin = request.headers.get("origin")
        local = f"{HOST_LOOPBACK}:{self.lan.port}"
        headers = {**request.headers, "host": local, albums.PHONE_HEADER: "1"}
        if origin is not None:
            headers["origin"] = f"http://{local}"
        passed = Request(
            request.method, path, headers, request.body, query=request.query
        )
        same_site = origin is None or self.lan.is_mine(origin)
        if same_site and request.method == _POST and path == STEP_PATH:
            return await phone_step(self.home, passed)  # an album on the TV (0444)
        if not phone_may(request, originals=self.originals) or not same_site:
            message = _(
                "The phone is read-only: the reports, the albums and the "
                "search. Open this page or run this step on the PC."
            )
            return json_response(HTTPStatus.FORBIDDEN, {"error": message})
        if request.method == _GET and path == PAGE_PATH:
            return Response(HTTPStatus.OK, page_of(self.phone_page), ContentType.HTML)
        return phone_marked(await asset_or_page(passed, self.home.handle))

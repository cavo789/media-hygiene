"""The routes of the people page: the page, the groups, the faces, the photos, names.

`GET /api/groups` the groups, `/api/section/<n>` every face of face `n`'s section,
`/api/sample/<n>` its sample (a folded section opened), `/face/<n>.jpg` a face and
`/photo/<n>.jpg` its photo (`pictures.py`); `POST /api/people` names, ignores or takes
faces from someone, in `config.toml`; `POST /api/aside` sets aside the photos of a
group, in the decisions file (`aside.py`). Nothing else is written. Like `review`:
loopback hosts only, JSON bodies only, from the page's own origin.
"""

from __future__ import annotations

from dataclasses import dataclass
from http import HTTPStatus
from typing import TYPE_CHECKING, Final

from media_hygiene.i18n import _
from media_hygiene.i18n.live import Page, page_of
from media_hygiene.people.aside import ASIDE_PATH
from media_hygiene.people.changes import NamesAsked, Naming
from media_hygiene.people.hidden import not_aside
from media_hygiene.people.pictures import JPEG, TAG_PREFIX, FacePictures, photo_tag
from media_hygiene.people.roster import Change
from media_hygiene.people.views import PageView, faces_view, sample_view
from media_hygiene.review.config_saving import save_refused
from media_hygiene.review.connection import serve_connection
from media_hygiene.review.http import ContentType, Response, is_local
from media_hygiene.review.serving import json_response, refused_post

if TYPE_CHECKING:
    import asyncio
    from concurrent.futures import Executor
    from pathlib import Path

    from media_hygiene.paths.host_paths import HostPathMapper
    from media_hygiene.people.alike import AlikeFinder
    from media_hygiene.people.aside import AsideDesk
    from media_hygiene.people.roster import Roster
    from media_hygiene.review.http import Request

PAGE_PATH: Final = "/"
GROUPS_PATH: Final = "/api/groups"
SECTION_PREFIX: Final = "/api/section/"
SAMPLE_PREFIX: Final = "/api/sample/"
CHANGE_PATH: Final = "/api/people"
_GET, _POST = "GET", "POST"


@dataclass(frozen=True, slots=True)
class PeopleApp:
    """Answers the browser from the roster; the pictures come from the worker pool."""

    roster: Roster
    mapper: HostPathMapper
    page: Page
    executor: Executor
    previews: Path | None = None  # the cache folder of previews, if any
    aside: AsideDesk | None = None  # None: no reports folder to set photos aside in
    alike: AlikeFinder | None = None  # None: no cache remembering who was set aside

    async def connection(
        self, reader: asyncio.StreamReader, writer: asyncio.StreamWriter
    ) -> None:
        """Serve one connection: its requests, in order.

        Args:
            reader: What the browser sends.
            writer: Where to answer.
        """
        await serve_connection(reader, writer, self.handle)

    async def handle(self, request: Request) -> Response:
        """Route a request.

        Args:
            request: The request.

        Returns:
            The response.
        """
        if not is_local(request):
            message = _("Open the page at 127.0.0.1 or localhost.")
            return Response(HTTPStatus.FORBIDDEN, message.encode())
        path = request.path
        if request.method == _POST and path == CHANGE_PATH:
            return refused_post(request) or self._change(request)
        if request.method == _POST and path == ASIDE_PATH:
            return refused_post(request) or self._aside(request)
        if request.method != _GET:
            return Response(HTTPStatus.METHOD_NOT_ALLOWED)
        return await self._get(path)

    async def _get(self, path: str) -> Response:
        """Serve the page, the groups, or a picture.

        Args:
            path: The path asked for.

        Returns:
            The response; 404 for anything else.
        """
        if path == PAGE_PATH:
            return Response(HTTPStatus.OK, page_of(self.page), ContentType.HTML)
        if path == GROUPS_PATH:
            return json_response(HTTPStatus.OK, self.state())
        for prefix, key in ((SECTION_PREFIX, "faces"), (SAMPLE_PREFIX, "shown")):
            if path.startswith(prefix):
                return json_response(HTTPStatus.OK, {key: self._faces(path, prefix)})
        if path.startswith(TAG_PREFIX):
            return photo_tag(self.roster.board, path)
        if path.endswith(JPEG):
            board = self.roster.board
            return await FacePictures(board, self.executor, self.previews).answer(path)
        return Response(HTTPStatus.NOT_FOUND)

    def _change(self, request: Request) -> Response:
        """Name, ignore or reject faces in `config.toml`, then send the new state.

        Args:
            request: `POST /api/people`.

        Returns:
            The new state with the line read back from the file, or an error.
        """
        try:
            asked = NamesAsked.model_validate_json(request.body)
            if asked.action != "ignore" and not asked.name.strip():
                raise ValueError(_("type a name first"))  # noqa: TRY301
            board = self.roster.board
            faces = asked.faces
            if asked.action in {
                "name",
                "move",
            }:  # never confirm a face of a photo set aside
                faces = not_aside(board, faces, self.view())
            naming = Naming(asked.name, board.ids(faces), board.ids(asked.removed))
            change = Change(asked.action, naming, asked.source)
            saved = self.roster.change(change)
        except (ValueError, TypeError, OSError) as exc:  # ValidationError included
            return save_refused(exc)
        return json_response(HTTPStatus.OK, {**self.state(), "saved": saved})

    def _aside(self, request: Request) -> Response:
        """Set aside the photos of a group, or take them back, then send the state.

        Args:
            request: `POST /api/aside`.

        Returns:
            The new state with what the decisions file holds, or an error.
        """
        if self.aside is None:
            return Response(HTTPStatus.NOT_FOUND)
        said = self.aside.answer(self.roster.board, request.body)
        if isinstance(said, Response):
            return said
        return json_response(HTTPStatus.OK, {**self.state(), "aside": said})

    def state(self) -> dict[str, object]:
        """The groups, how many of their photos are set aside, the faces like theirs.

        Returns:
            The state the page reads.
        """
        view = self.view()
        state = self.roster.state(view)
        alike = [] if self.alike is None else self.alike.view(view)
        can = self.aside is not None
        return {**state, "can_aside": can, "chosen": len(view.aside), "alike": alike}

    def view(self) -> PageView:
        """Host paths, and the files set aside as the decisions file holds them.

        Returns:
            The view of the page.
        """
        aside = frozenset() if self.aside is None else self.aside.paths()
        return PageView(self.mapper.to_host, aside)

    def _faces(self, path: str, prefix: str) -> list[dict[str, object]]:
        """Every face, or the sample, of the section holding face `n`.

        Args:
            path: `<prefix><n>`.
            prefix: `SECTION_PREFIX` (every face) or `SAMPLE_PREFIX`.

        Returns:
            Them; none for a number no section shows.
        """
        found = self.roster.section(path.removeprefix(prefix), self.view())
        if found is None:
            return []
        host, board = self.mapper.to_host, self.roster.board
        if prefix == SAMPLE_PREFIX:
            return sample_view(board, found, host)
        return faces_view(board, found.faces, host)

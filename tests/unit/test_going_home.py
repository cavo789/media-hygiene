"""*Back to the home page* of a page typed in the console (0512)."""

from __future__ import annotations

import asyncio
from http import HTTPStatus
from typing import TYPE_CHECKING

import pytest
import typer

from media_hygiene.cli.context import user_errors
from media_hygiene.constants import ExitCode
from media_hygiene.errors import PageClosed, WentHome
from media_hygiene.review.ending import STOP_PATH, Ending, EndingDoor
from media_hygiene.review.going_home import STOPPED, TYPED_VARIABLE, raise_if_left
from media_hygiene.review.http import Request, Response
from tests.support.runtime import make_locations, make_runtime

if TYPE_CHECKING:
    from pathlib import Path


class _Page:
    """A page answering nothing of its own."""

    async def handle(self, _request: Request) -> Response:
        """Answer 404."""
        return Response(HTTPStatus.NOT_FOUND)


def _stopped() -> int | None:
    """The code asked for by `POST /api/stop`."""
    ending = Ending()
    headers = {"host": "127.0.0.1:8765", "content-type": "application/json"}
    request = Request("POST", STOP_PATH, headers, b"{}")
    response = asyncio.run(EndingDoor(_Page(), ending).handle(request))
    assert response.status == HTTPStatus.OK
    return ending.asked


def test_a_page_of_the_home_loop_stops_with_0(monkeypatch: pytest.MonkeyPatch) -> None:
    """Opened from home, the loop of `mh` waits behind it: 0, as before."""
    monkeypatch.delenv(TYPED_VARIABLE, raising=False)
    assert _stopped() == STOPPED


def test_a_page_typed_asks_mh_for_the_home_page(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Typed under `mh`: the code on which it starts the home page."""
    monkeypatch.setenv(TYPED_VARIABLE, "1")
    assert _stopped() == ExitCode.GO_HOME


@pytest.mark.parametrize(
    ("code", "left"), [(ExitCode.PAGE_CLOSED, PageClosed), (ExitCode.GO_HOME, WentHome)]
)
def test_the_command_ends_with_the_same_code(
    code: ExitCode, left: type[Exception], tmp_path: Path
) -> None:
    """Raised through the command, then its exit code: what `mh` reads."""
    with pytest.raises(left):
        raise_if_left(code)
    output = make_runtime(make_locations(tmp_path)).output
    with pytest.raises(typer.Exit) as ended, user_errors(output):
        raise_if_left(code)
    assert ended.value.exit_code == code


def test_a_step_chosen_is_no_way_out() -> None:
    """0 and a step's code go back to the command, which acts on them."""
    raise_if_left(STOPPED)
    raise_if_left(119)

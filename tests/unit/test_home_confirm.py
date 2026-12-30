"""0586: one question before a step that writes, in the page, its count checked."""

from __future__ import annotations

import asyncio
import json
from http import HTTPStatus
from typing import TYPE_CHECKING, Final, cast

import pytest

from media_hygiene.cli.home_confirm import apply_ask
from media_hygiene.cli.home_state import home_state
from media_hygiene.review.apply_api import ApplyDesk, ApplyOffer, ApplyStep
from media_hygiene.review.apply_relay import ApplyRelay
from media_hygiene.review.ending import Ending
from media_hygiene.review.home_parts import HomeAsk, HomePending, PendingPage
from media_hygiene.review.home_step import step_response
from media_hygiene.review.http import Request
from media_hygiene.review.step_door import StepDoor
from media_hygiene.review.step_watch import WATCH
from media_hygiene.services.next_command import LAUNCHER_STEPS_VARIABLE
from media_hygiene.services.step_channel import QUIET_VARIABLE
from tests.support.runtime import make_locations, make_runtime

if TYPE_CHECKING:
    from collections.abc import Mapping
    from pathlib import Path

    from media_hygiene.review.home_views import HomeAction, HomeState

_JSON: Final = {"host": "127.0.0.1", "content-type": "application/json"}
_ASKED: Final = ("clean", "clean-delete", "import", "import-folder", "sort", "apply")


@pytest.fixture(name="quiet_mh")
def _quiet_mh(monkeypatch: pytest.MonkeyPatch) -> None:
    """An mh that keeps the server up and runs steps without its window."""
    monkeypatch.setenv(LAUNCHER_STEPS_VARIABLE, WATCH.kept)
    monkeypatch.setenv(QUIET_VARIABLE, "1")


def _post(
    folder: Path, state: HomeState, body: Mapping[str, object]
) -> tuple[int, dict[str, object]]:
    """Send a step chosen, as the page does."""
    door = StepDoor(
        lambda: state,
        Ending(),
        folder,
        relays_steps=True,
        relays_fields=True,
        keeps=True,
    )
    request = Request("POST", "/api/step", _JSON, json.dumps(body).encode())
    reply = asyncio.run(step_response(door, request))
    return reply.status, json.loads(reply.body or b"{}")


def _words(folder: Path) -> list[str]:
    """The words handed to mh."""
    written = json.loads((folder / WATCH.now).read_text("utf-8"))
    assert written["quiet"] is ("--yes" in written["words"])
    return cast("list[str]", written["words"])


@pytest.mark.usefixtures("quiet_mh")
def test_each_step_that_writes_asks_in_the_page(tmp_path: Path) -> None:
    """Its title, where the files go and the undo line; an audit asks nothing."""
    state = home_state(make_runtime(make_locations(tmp_path)))
    for name in _ASKED:
        action = state.action(name)
        assert action is not None
        assert action.ask is not None, name
        assert action.ask.title.endswith("?")
        assert any("undo" in line for line in action.ask.lines), name
    audit = state.action("audit")
    assert audit is not None
    assert audit.ask is None


def test_an_older_mh_keeps_its_own_question(tmp_path: Path) -> None:
    """Nothing asked twice: the page asks only when mh does not."""
    state = home_state(make_runtime(make_locations(tmp_path)))
    assert all(action.ask is None for action in state.actions)


def _state(tmp_path: Path, ask: HomeAsk | None) -> tuple[HomeState, HomeAction]:
    """A home page whose *clean* asks this."""
    state = home_state(make_runtime(make_locations(tmp_path)))
    clean = next(each for each in state.actions if each.name == "clean")
    clean = clean.model_copy(update={"ask": ask, "number": 2, "command": "mh clean"})
    return state.model_copy(update={"actions": (clean,)}), clean


@pytest.mark.usefixtures("quiet_mh")
def test_confirmed_in_the_page_the_step_asks_nothing_more(tmp_path: Path) -> None:
    """`--yes` is the server's to add, once the very question was answered."""
    ask = HomeAsk(title="Set 3 aside?", lines=(), yes="Set aside")
    state, _clean = _state(tmp_path, ask)
    body = {"number": 2, "command": "mh clean"}
    answer = {"choice": "yes", "asked": "Set 3 aside?"}
    status, said = _post(tmp_path, state, {**body, "answer": answer})
    assert status == HTTPStatus.OK
    assert said["quiet"] is True
    assert _words(tmp_path) == ["clean", "--yes"]


@pytest.mark.usefixtures("quiet_mh")
def test_a_count_changed_since_is_shown_again(tmp_path: Path) -> None:
    """The title holds the count: another one is refused, nothing handed to mh."""
    state, _clean = _state(tmp_path, HomeAsk(title="Set 4 aside?", lines=(), yes="x"))
    answer = {"choice": "yes", "asked": "Set 3 aside?"}
    body = {"number": 2, "command": "mh clean", "answer": answer}
    assert _post(tmp_path, state, body)[0] == HTTPStatus.CONFLICT
    assert not (tmp_path / WATCH.now).exists()


@pytest.mark.usefixtures("quiet_mh")
def test_without_an_answer_mh_asks_in_its_window(tmp_path: Path) -> None:
    """A page that did not ask never starts a writing step without a question."""
    state, _clean = _state(tmp_path, HomeAsk(title="Set 3 aside?", lines=(), yes="x"))
    status, said = _post(tmp_path, state, {"number": 2, "command": "mh clean"})
    assert (status, said["quiet"]) == (HTTPStatus.OK, False)
    assert _words(tmp_path) == ["clean"]


@pytest.mark.usefixtures("quiet_mh")
def test_a_first_sort_may_try_the_latest_month(tmp_path: Path) -> None:
    """0640's offer is a second button; without that button, it is not a way in."""
    ask = HomeAsk(title="Move?", lines=(), yes="Move", trial="Latest month")
    state, clean = _state(tmp_path, ask)
    sort = clean.model_copy(update={"command": "mh sort"})
    state = state.model_copy(update={"actions": (sort,)})
    answer = {"choice": "trial", "asked": "Move?"}
    body = {"number": 2, "command": "mh sort", "answer": answer}
    assert _post(tmp_path, state, body)[0] == HTTPStatus.OK
    assert _words(tmp_path) == ["sort", "--trial", "latest", "--yes"]


@pytest.mark.usefixtures("quiet_mh")
def test_a_folder_typed_in_a_form_is_confirmed_too(tmp_path: Path) -> None:
    """`import <folder>`: its words, then `--yes`."""
    state = home_state(make_runtime(make_locations(tmp_path)))
    action = state.action("import-folder")
    assert action is not None
    assert action.ask is not None
    answer = {"choice": "yes", "asked": action.ask.title}
    body = {"name": "import-folder", "fields": {"path": "E:\\DCIM"}, "answer": answer}
    assert _post(tmp_path, state, body)[0] == HTTPStatus.OK
    assert _words(tmp_path) == ["import", "E:\\DCIM", "--yes"]


@pytest.mark.usefixtures("quiet_mh")
def test_apply_now_shows_its_question_then_runs(tmp_path: Path) -> None:
    """The first click is answered with the count of each page; the second runs."""
    pages = (
        PendingPage(label="Library", count=2),
        PendingPage(label="People", count=1),
    )
    ask = apply_ask(HomePending(total=3, pages=pages))
    step = ApplyStep(7, "mh clean --decisions", ask)
    desk = ApplyDesk(
        ApplyOffer(lambda: step, lambda: True),
        Ending(),
        ApplyRelay(tmp_path, beside=True),
    )
    said = json.loads(asyncio.run(desk.answer(b"{}")).body)
    assert "3" in said["ask"]["title"]
    assert said["ask"]["lines"][0] == "Library (2) · People (1)"
    assert not (tmp_path / WATCH.now).exists()
    stale = {"answer": {"choice": "yes", "asked": "Apply 2 choices?"}}
    again = json.loads(asyncio.run(desk.answer(json.dumps(stale).encode())).body)
    assert again == said
    agreed = {"answer": {"choice": "yes", "asked": ask.title}}
    ran = json.loads(asyncio.run(desk.answer(json.dumps(agreed).encode())).body)
    assert ran["quiet"] is True
    assert _words(tmp_path) == ["clean", "--decisions", "--yes"]
    refused = asyncio.run(desk.answer(b'{"answer": 3}'))
    assert refused.status == HTTPStatus.BAD_REQUEST

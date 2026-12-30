"""0586: the output of a quiet step and its Stop, asked by the page of the PC."""

from __future__ import annotations

import asyncio
import json
from http import HTTPStatus
from typing import TYPE_CHECKING, Final

import pytest

from media_hygiene.review.home_paths import HOME_PATHS
from media_hygiene.review.http import Request
from media_hygiene.review.lan_paths import phone_may
from media_hygiene.review.step_api import (
    STEP_OUTPUT_PATH,
    STEP_STOP_PATH,
    step_route,
)
from media_hygiene.review.step_watch import keep_step
from media_hygiene.services.step_channel import QUIET_VARIABLE, WATCH, stop_asked

if TYPE_CHECKING:
    from pathlib import Path

_JSON: Final = {"host": "127.0.0.1", "content-type": "application/json"}
_READ: Final = Request("GET", STEP_OUTPUT_PATH, _JSON, b"")


def _stopping(body: bytes) -> Request:
    """`POST /api/step/stop`, as the page sends it."""
    return Request("POST", STEP_STOP_PATH, _JSON, body)


def _asked(folder: Path, request: Request) -> tuple[int, dict[str, object]]:
    """Ask one of the routes."""
    reply = asyncio.run(step_route(folder, request))
    assert reply is not None
    return reply.status, json.loads(reply.body or b"{}")


def _kept(folder: Path, *words: str) -> str:
    """Hand a step to mh: its id."""
    reply = asyncio.run(keep_step(folder, words, " ".join(("mh", *words))))
    assert reply.status == HTTPStatus.OK
    return str(json.loads(reply.body)["id"])


def _stop(folder: Path, step: str) -> tuple[int, dict[str, object]]:
    """Click Stop on a step."""
    return _asked(folder, _stopping(json.dumps({"id": step}).encode()))


def test_the_output_is_read_as_it_grows(tmp_path: Path) -> None:
    """Empty before the first line, then the lines."""
    assert _asked(tmp_path, _READ)[1] == {"output": ""}
    (tmp_path / WATCH.output).write_text("one\n", "utf-8")
    assert _asked(tmp_path, _READ)[1] == {"output": "one\n"}


def test_stop_is_written_for_the_step_running(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Only the step shown, while it runs, and only one that looks for the file."""
    monkeypatch.setenv(QUIET_VARIABLE, "1")
    step = _kept(tmp_path, "clean", "--yes")
    assert _stop(tmp_path, "another")[0] == HTTPStatus.CONFLICT
    assert _stop(tmp_path, step)[0] == HTTPStatus.OK
    assert stop_asked(tmp_path, step)
    (tmp_path / WATCH.now).unlink()
    (tmp_path / WATCH.done).write_text(json.dumps({"id": step, "code": 0}), "utf-8")
    status, said = _stop(tmp_path, step)
    assert (status, said["error"]) == (
        HTTPStatus.CONFLICT,
        "This step has ended already.",
    )


@pytest.mark.parametrize("word", ["push", "tags"])
def test_a_step_nobody_can_stop_says_so(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, word: str
) -> None:
    """A command of the host, or one running in the window: refused, no file."""
    monkeypatch.setenv(QUIET_VARIABLE, "1")
    step = _kept(tmp_path, word)
    assert _stop(tmp_path, step)[0] == HTTPStatus.CONFLICT
    assert not (tmp_path / WATCH.stop).exists()


def test_a_body_that_is_no_step_is_refused(tmp_path: Path) -> None:
    """Neither JSON nor another page's form stops anything."""
    assert _asked(tmp_path, _stopping(b"{}"))[0] == HTTPStatus.BAD_REQUEST
    plain = Request("POST", STEP_STOP_PATH, {"host": "127.0.0.1"}, b'{"id": "x"}')
    reply = asyncio.run(step_route(tmp_path, plain))
    assert reply is not None
    assert reply.status != HTTPStatus.OK


def test_a_phone_reads_neither_the_output_nor_stops() -> None:
    """The output names files: a phone sees only how far the step is."""
    assert not phone_may(Request("GET", STEP_OUTPUT_PATH, {}, b""))
    assert not phone_may(Request("POST", STEP_STOP_PATH, {}, b""))


def test_the_home_server_sends_both_routes_to_the_home_page() -> None:
    """Else the page of the library answers them, 404: seen in a real run."""
    assert {STEP_OUTPUT_PATH, STEP_STOP_PATH} <= HOME_PATHS

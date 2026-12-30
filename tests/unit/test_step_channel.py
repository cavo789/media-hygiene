"""0506, 0586: the steps `mh` runs without its window, their output, their Stop."""

from __future__ import annotations

import json
import threading
from typing import TYPE_CHECKING

import pytest

from media_hygiene.review.step_files import StepState, read_state
from media_hygiene.services.step_channel import (
    QUIET_VARIABLE,
    STEP_VARIABLE,
    WATCH,
    ask_stop,
    confirmed,
    forget_step,
    quiet_steps,
    runs_quiet,
    stop_asked,
    stoppable,
    taken_back,
)
from media_hygiene.services.step_output import read_output
from media_hygiene.services.step_stop import listen_for_stop

if TYPE_CHECKING:
    from pathlib import Path


@pytest.mark.parametrize(
    "command",
    [
        "audit",
        "share --album Crete",
        "push",
        "pull",
        "shortcut",
        "explorer --remove",
        "folders add",
        "clean --yes",
        "undo 20260101 --yes",
        "purge 20260101 --yes",
    ],
)
def test_a_step_that_asks_nothing_runs_without_the_window(command: str) -> None:
    """Nobody is needed in the window of mh: its output goes to the page."""
    assert runs_quiet(tuple(command.split()))


@pytest.mark.parametrize(
    "command",
    [
        "",
        "clean",  # nobody confirmed it: its question is asked in the window
        "sort",
        "import",
        "undo",
        "folders add --backup \\\\nas\\photos",  # asks the password of the NAS
        "update",
        "undo --pick --yes",
        "import --phone --yes",
        "restore",
        "classify",
        "import --phone",
    ],
)
def test_a_step_that_may_ask_keeps_the_window(command: str) -> None:
    """Whatever may ask something is seen where it asks."""
    assert not runs_quiet(tuple(command.split()))


def test_only_a_step_in_a_container_can_be_stopped() -> None:
    """A command of Windows itself looks for no file: the page shows no Stop."""
    assert stoppable(("audit",))
    assert stoppable(("clean", "--yes"))
    assert not stoppable(("push",))
    assert not stoppable(("clean",))
    assert taken_back(("clean", "--yes"))
    assert not taken_back(("audit",))
    assert not taken_back(("purge", "x", "--yes"))


def test_yes_is_added_only_for_an_mh_that_runs_quiet_steps(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """An older mh keeps its own question: nothing is confirmed twice, nor never."""
    monkeypatch.delenv(QUIET_VARIABLE, raising=False)
    assert not quiet_steps()
    assert confirmed(("clean",)) == ("clean",)
    monkeypatch.setenv(QUIET_VARIABLE, "1")
    assert confirmed(("clean",)) == ("clean", "--yes")
    assert confirmed(("clean", "--yes")) == ("clean", "--yes")
    assert confirmed(("restore",)) == ("restore",)


def test_the_output_is_plain_and_only_its_end(tmp_path: Path) -> None:
    """Colours, titles and carriage returns left out; a long run keeps whole lines."""
    assert not read_output(tmp_path)
    file = tmp_path / WATCH.output
    file.write_bytes(
        b"\x1b]0;mh audit...\x07\x1b[32m\xe2\x9c\x85 caf\xc3\xa9\x1b[0m\r\nend\n"
    )
    assert read_output(tmp_path) == "✅ café\nend\n"
    file.write_text("".join(f"line {number}\n" for number in range(20_000)), "utf-8")
    lines = read_output(tmp_path).splitlines()
    assert lines[-1] == "line 19999"
    assert lines[0].startswith("line ")
    assert len(lines) < 2_000


def test_a_stop_is_for_the_step_shown_only(tmp_path: Path) -> None:
    """The file names the step: the next one is not stopped by it, and it is dropped."""
    assert not stop_asked(tmp_path, "s1")
    ask_stop(tmp_path, "s1")
    assert stop_asked(tmp_path, "s1")
    assert not stop_asked(tmp_path, "s2")
    forget_step(tmp_path)
    assert not stop_asked(tmp_path, "s1")


def test_the_step_s_own_container_ends_as_on_ctrl_c(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """It looks for the file of its own id, then interrupts itself, once."""
    monkeypatch.setattr("media_hygiene.services.step_stop.LOOK_SECONDS", 0.01)
    monkeypatch.delenv(STEP_VARIABLE, raising=False)
    assert listen_for_stop(tmp_path) is None  # a command typed: nobody listens
    monkeypatch.setenv(STEP_VARIABLE, "s2")
    stopped = threading.Event()
    thread = listen_for_stop(tmp_path, stopped.set)
    assert thread is not None
    ask_stop(tmp_path, "s1")
    assert not stopped.wait(0.1)
    ask_stop(tmp_path, "s2")
    assert stopped.wait(5)
    thread.join(5)
    assert not thread.is_alive()


def test_the_state_says_what_the_server_noted_of_that_step(tmp_path: Path) -> None:
    """Quiet, its command, its Stop and undo; a question waiting; nothing of another."""
    asked = {"id": "s1", "quiet": True, "stops": True, "undo": True, "command": "mh x"}
    (tmp_path / WATCH.asked).write_text(json.dumps(asked), "utf-8")
    (tmp_path / WATCH.running).write_text('{"id": "s1", "asks": true}', "utf-8")
    state = read_state(tmp_path)
    assert state["state"] == StepState.RUNNING
    assert (state["quiet"], state["stops"], state["undo"]) == (True, True, True)
    assert (state["command"], state["asks"]) == ("mh x", True)
    (tmp_path / WATCH.running).write_text('{"id": "s0"}', "utf-8")
    assert "quiet" not in read_state(tmp_path)

"""0787: a NAS is asked in a bounded time, once a minute, never twice at once."""

from __future__ import annotations

import threading
from pathlib import Path
from typing import TYPE_CHECKING

from media_hygiene.paths import nas_gate
from media_hygiene.paths.nas_gate import AGAIN_S, FRESH_S, NasGate

if TYPE_CHECKING:
    import pytest

_SHARE = Path("/data/unc/NAS/Backup")


class _Nas:
    """A NAS: awake, refusing, or asleep (the read hangs until it wakes up)."""

    def __init__(self) -> None:
        """Awake, never asked."""
        self.asked = 0
        self.refuses = False
        self.awake = threading.Event()
        self.awake.set()

    def look(self, _share: Path) -> None:
        """Answer as the kernel does."""
        self.asked += 1
        self.awake.wait(5)
        if self.refuses:
            raise OSError


class _Clock:
    """The time, moved by hand."""

    def __init__(self) -> None:
        """At some moment."""
        self.now = 100.0

    def __call__(self) -> float:
        """Now."""
        return self.now


def test_an_answer_is_believed_a_minute_and_a_silence_ten_seconds() -> None:
    """The NAS is not kept awake by the questions; switched on, it is found again."""
    nas, clock = _Nas(), _Clock()
    gate = NasGate(nas.look, clock)
    assert gate.answers(_SHARE)
    clock.now += FRESH_S - 1
    assert gate.answers(_SHARE)
    assert nas.asked == 1
    nas.refuses = True
    clock.now += 2
    assert not gate.answers(_SHARE)
    clock.now += AGAIN_S - 1
    assert not gate.answers(_SHARE)
    assert nas.asked == 2
    nas.refuses = False
    clock.now += 2
    assert gate.answers(_SHARE)


def test_a_nas_asleep_is_silent_in_time_and_asked_by_one_thread_only(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """The read hangs: the caller goes on, no second thread piles up behind it."""
    monkeypatch.setattr(nas_gate, "PROBE_S", 0.05)
    nas = _Nas()
    nas.awake.clear()
    gate = NasGate(nas.look)
    assert not gate.answers(_SHARE)
    assert not gate.answers(_SHARE)
    assert nas.asked == 1
    asked = gate._asked[_SHARE]  # noqa: SLF001  # pylint: disable=protected-access
    nas.awake.set()
    assert asked.done.wait(5)
    assert gate.answers(_SHARE)


def test_what_is_drawn_at_every_page_asks_nothing() -> None:
    """`heard`: the last answer, a NAS never asked taken for there."""
    nas = _Nas()
    gate = NasGate(nas.look)
    assert gate.heard(_SHARE)
    gate.silent(_SHARE)
    assert not gate.heard(_SHARE)
    assert nas.asked == 0

"""Whether a NAS mounted answers, asked without ever hanging on it (0787).

A NAS that falls asleep during a session leaves its share mounted: any read on it then
waits for minutes, in the kernel. Before reading, a page asks this gate: one `stat` of
the share, in a thread of its own, waited for `PROBE_S` at most. While that thread
hangs, the share is silent and no other one starts; an answer is believed a minute, so
that a NAS is not kept awake by the questions themselves.
"""

from __future__ import annotations

import os
import threading
import time
from dataclasses import dataclass, field
from typing import TYPE_CHECKING, Final

if TYPE_CHECKING:
    from collections.abc import Callable
    from pathlib import Path

PROBE_S: Final = 3.0  # a share that has not answered by then is silent
FRESH_S: Final = 60.0  # an answer is believed that long: one question a minute
AGAIN_S: Final = 10.0  # a silence, that long only: a NAS just switched on is found


@dataclass(slots=True)
class _Probe:
    """One question to a share: its thread sets `answered`, then `done`."""

    since: float
    done: threading.Event = field(default_factory=threading.Event)
    answered: bool = False


@dataclass(slots=True)
class NasGate:
    """What is known of each share; safe to ask from several threads."""

    look: Callable[[Path], object] = os.stat
    clock: Callable[[], float] = time.monotonic
    _known: dict[Path, tuple[bool, float]] = field(default_factory=dict)
    _asked: dict[Path, _Probe] = field(default_factory=dict)
    _lock: threading.Lock = field(default_factory=threading.Lock)

    def answers(self, share: Path) -> bool:
        """Tell whether a share can be read now, within `PROBE_S`.

        Args:
            share: Its mount point.

        Returns:
            True when it answered, now or less than a minute ago.
        """
        with self._lock:
            known = self._known.get(share)
            if known is not None:
                answered, at = known
                if self.clock() - at < (FRESH_S if answered else AGAIN_S):
                    return answered
            probe = self._asked.get(share)
            if probe is None:
                probe = self._asked[share] = _Probe(self.clock())
                threading.Thread(
                    target=self._ask, args=(share, probe), name="nas", daemon=True
                ).start()
        probe.done.wait(max(0.0, probe.since + PROBE_S - self.clock()))
        return probe.answered

    def heard(self, share: Path) -> bool:
        """The last answer of a share, without asking it anything.

        For what is drawn at every page: neither a wait nor a disk spun up for it.

        Args:
            share: Its mount point.

        Returns:
            True when it answered, or was never asked.
        """
        with self._lock:
            known = self._known.get(share)
        return known is None or known[0]

    def silent(self, share: Path) -> None:
        """A read went over its time: the share is silent until asked again.

        Args:
            share: Its mount point.
        """
        with self._lock:
            self._known[share] = (False, self.clock())

    def _ask(self, share: Path, probe: _Probe) -> None:
        """Look at the share, however long it takes, then record its answer.

        Args:
            share: Its mount point.
            probe: The question.
        """
        try:
            self.look(share)
            answered = True
        except OSError:
            answered = False
        with self._lock:
            probe.answered = answered
            self._known[share] = (answered, self.clock())
            self._asked.pop(share, None)
        probe.done.set()

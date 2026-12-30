"""A quiet step stopped from the page: its own container looks for the stop file.

`mh` gives the container of a quiet step its id (`STEP_VARIABLE`); a thread then looks
twice a second whether the page asked this very step to stop (`step_channel`), and sends
the process the signal of Ctrl+C. The step so ends the way it always could: the current
file finished, the journal closed, what was done undoable. Nothing is killed from
outside, and no port is opened for it.
"""

from __future__ import annotations

import os
import signal
import threading
from typing import TYPE_CHECKING, Final

from media_hygiene.services.step_channel import STEP_VARIABLE, stop_asked

if TYPE_CHECKING:
    from collections.abc import Callable
    from pathlib import Path

LOOK_SECONDS: Final = 0.5


def _interrupt() -> None:
    """Send this process the signal of Ctrl+C."""
    os.kill(os.getpid(), signal.SIGINT)


def listen_for_stop(
    folder: Path, interrupt: Callable[[], None] = _interrupt
) -> threading.Thread | None:
    """Look for the page's Stop while the command runs, when `mh` runs it quiet.

    Args:
        folder: The reports folder.
        interrupt: What a Stop does; Ctrl+C by default.

    Returns:
        The thread looking, a daemon; None for a command typed.
    """
    step = os.environ.get(STEP_VARIABLE)
    if not step:
        return None
    thread = threading.Thread(target=_look, args=(folder, step, interrupt), daemon=True)
    thread.start()
    return thread


def _look(folder: Path, step: str, interrupt: Callable[[], None]) -> None:
    """Wait for the stop file of a step, then interrupt once.

    Args:
        folder: The reports folder.
        step: The step's id.
        interrupt: What a Stop does.
    """
    pause = threading.Event()
    while not stop_asked(folder, step):
        pause.wait(LOOK_SECONDS)
    interrupt()

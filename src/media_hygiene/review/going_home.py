"""What *Back to the home page* ends a page with: the code `mh` acts on (0512).

A page opened from the home page ends with 0: the loop of `mh` waits behind it and
shows home again. A page typed in the console (`mh review`) has no loop behind it: `mh`
says so (`TYPED_VARIABLE`) and the page ends with `ExitCode.GO_HOME`, on which `mh`
starts the home page in the same window and tab. Raised as `WentHome`, like a closed
tab: nothing is left to say in the console, the home page says what comes next.
"""

from __future__ import annotations

import os
from typing import Final

from media_hygiene.constants import ExitCode
from media_hygiene.errors import PageClosed, WentHome

TYPED_VARIABLE: Final = "MEDIA_HYGIENE_LAUNCHER_TYPED"
STOPPED: Final = 0  # the exit code of a page the loop of `mh` waits behind


def stop_code() -> int:
    """The code a page's *Back to the home page* ends its server with.

    Returns:
        `ExitCode.GO_HOME` for a page typed under `mh`, else 0.
    """
    return ExitCode.GO_HOME if os.environ.get(TYPED_VARIABLE) else STOPPED


def raise_if_left(code: int) -> None:
    """End the command at once when the user left the page, nothing else to say.

    Args:
        code: The code the page ended with.

    Raises:
        PageClosed: Its tab was closed and none came back (0262).
        WentHome: Typed in the console, it goes back to the home page (0512).
    """
    if code == ExitCode.PAGE_CLOSED:
        raise PageClosed
    if code == ExitCode.GO_HOME:
        raise WentHome

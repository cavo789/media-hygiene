"""Say in the window of `mh` why a page could not show a picture (0313).

A tile whose picture failed only showed 📷: nothing told a file gone from the PC, a
folder not mounted, a damaged photo and a worker process that died apart. One line per
file and per run of the server: the page asks a failed picture again once.
"""

from __future__ import annotations

import asyncio
import logging
from typing import TYPE_CHECKING, Final

if TYPE_CHECKING:
    from pathlib import Path

_LOGGER: Final = logging.getLogger(__name__)
_SAID: Final[set[str]] = set()


def why_not_shown(source: Path) -> str:
    """Tell why a file gave no picture: it cannot be read, or not decoded.

    Args:
        source: The file, in the container.

    Returns:
        The reason, one line.
    """
    try:
        with source.open("rb") as file:
            file.read(1)
    except OSError as exc:
        return exc.strerror or type(exc).__name__
    return "read, but not decoded as a picture"


async def say_not_shown(source: Path, reason: str = "") -> None:
    """Log one line for a picture that failed, the first time only.

    Args:
        source: The file, in the container.
        reason: Why, when it is no fault of this file: said once for them all; else the
            file is read to tell.
    """
    key = reason or str(source)
    if key in _SAID:
        return
    _SAID.add(key)
    why = reason or await asyncio.to_thread(why_not_shown, source)
    _LOGGER.warning("No preview of %r: %s", str(source), why)

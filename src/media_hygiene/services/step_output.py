"""What a quiet step prints, as the page shows it while it runs (0506).

`mh` copies each line into a file of the reports folder (`step_channel`); the page reads
its end only: a run of hours prints more than a dialog can hold.
"""

from __future__ import annotations

import os
import re
from typing import TYPE_CHECKING, Final

from media_hygiene.services.step_channel import WATCH

if TYPE_CHECKING:
    from pathlib import Path

_TAIL_BYTES: Final = 32_768  # the end of a long output is what the page shows
_TAIL_CHARACTERS: Final = 8_000
# Colours, window titles, bells, the carriage returns of Windows.
_ANSI: Final = re.compile(
    r"\x1b\[[0-9;?]*[ -/]*[@-~]|\x1b\][^\x07\x1b]*(?:\x07|\x1b\\)|[\x00-\x08\x0b-\x1f]"
)


def read_output(folder: Path) -> str:
    """Read the end of what the quiet step printed, colours left out.

    Args:
        folder: The reports folder.

    Returns:
        Its last lines, whole; empty when there is none.
    """
    try:
        with (folder / WATCH.output).open("rb") as file:
            size = file.seek(0, os.SEEK_END)
            file.seek(max(0, size - _TAIL_BYTES))
            raw = file.read()
    except OSError:
        return ""
    text = _ANSI.sub("", raw.decode("utf-8", "ignore"))
    cut = size > _TAIL_BYTES or len(text) > _TAIL_CHARACTERS
    text = text[-_TAIL_CHARACTERS:]
    return text.partition("\n")[2] if cut else text

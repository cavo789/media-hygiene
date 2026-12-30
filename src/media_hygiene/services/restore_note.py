"""The note of the last restore tried, in `/cache/restore-tried.json` (0776).

Written by `restore_try` alone, once the copies were compared: the home page's card
reads it. `/cache` erased, no restore was ever tried as far as the card knows.
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from datetime import datetime
from typing import TYPE_CHECKING, Final

if TYPE_CHECKING:
    from pathlib import Path

TRY_NOTE: Final = "restore-tried.json"


@dataclass(frozen=True, slots=True)
class RestoreTry:
    """A few photos copied back from the backup to a temporary folder, compared."""

    at: datetime
    target: str  # the backup folder, as Windows writes it
    tried: int
    good: int  # came back with the bytes of the backup, and of the PC's photo

    @property
    def passed(self) -> bool:
        """Tell whether every photo came back.

        Returns:
            True when at least one was tried and all are good.
        """
        return 0 < self.tried == self.good


def note_try(cache_dir: Path, made: RestoreTry) -> RestoreTry | None:
    """Write the note, then read it back from the disk.

    Args:
        cache_dir: Cache mount point.
        made: The try.

    Returns:
        What the disk holds now.

    Raises:
        OSError: The cache cannot be written.
    """
    note = {
        "at": made.at.isoformat(),
        "target": made.target,
        "tried": made.tried,
        "good": made.good,
    }
    path = cache_dir / TRY_NOTE
    draft = path.with_suffix(".part")
    draft.write_text(json.dumps(note), "utf-8")
    draft.replace(path)
    return last_try(cache_dir)


def last_try(cache_dir: Path) -> RestoreTry | None:
    """Read the note.

    Args:
        cache_dir: Cache mount point.

    Returns:
        The last try; None when there is none, or the note does not read.
    """
    try:
        note = json.loads((cache_dir / TRY_NOTE).read_text("utf-8"))
        return RestoreTry(
            datetime.fromisoformat(note["at"]),
            str(note["target"]),
            int(note["tried"]),
            int(note["good"]),
        )
    except OSError, ValueError, KeyError, TypeError:
        return None

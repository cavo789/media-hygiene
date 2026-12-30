"""What the last proven push found in its target: a NAS copy as cover (0781, 0698).

A photo pushed to the NAS, then set aside (a near duplicate, a burst shot), still has
its copy there until the next push moves it into `.removed`. The closing run of a push
(`push_cover`) lists the target anyway: what it found is kept beside the index, in
`/cache/nas-cover.json` (`nas_cover_file`), by container path: size, date, and the
SHA-256 of the first and last 64 KiB read back from the target. A file set aside counts
as *only on the NAS* when the same path there has its size and date, and those bytes:
never by its name alone. An entry whose bytes were not read back yet covers nothing.

What changes it:

- a push starting (or `push --undo`) takes it out of use before Windows renames
  anything: interrupted, nothing is claimed until a push ends;
- a push proven replaces it, whatever its target (`--to` elsewhere: the old target's
  copies no longer count, the safe side);
- a plan that no longer finds in the same target what it lists (the folder moved or
  emptied on the NAS) takes it out of use too, whatever the user answers;
- the next push moves the copy of a file set aside into `.removed`, never listed: it is
  emptied after `[push] keep_removed_days`;
- `/cache` erased: no listing, nothing is claimed; a purge or an undo takes the file out
  of the quarantine: nothing asks for its cover.

A copy deleted on the NAS by hand, or the folder moved there, still counts until the
next `mh push` looks: `purge` says which folder was listed, and when.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import TYPE_CHECKING

from media_hygiene.plan.push_entries import Stat
from media_hygiene.scan.hashing import partial_digest

if TYPE_CHECKING:
    from collections.abc import Mapping
    from datetime import datetime

    from media_hygiene.actions.journal import JournalEntry


@dataclass(frozen=True, slots=True)
class Held:
    """A file of the target: its size and date, its ends' digest once read back."""

    stat: Stat
    ends: str | None = None  # `partial_digest`, read from the target


@dataclass(frozen=True, slots=True)
class NasCover:
    """The files the last proven push found in its target, by container path."""

    run_id: str = ""
    target: str = ""  # as Windows writes it
    made: datetime | None = None  # None: no listing
    files: Mapping[str, Held] = field(default_factory=dict)  # casefolded paths

    def lists(self, entry: JournalEntry) -> bool:
        """Tell whether the target held a file of this path, size and date, read back.

        Args:
            entry: The journal entry of a file set aside.

        Returns:
            True when it did: enough for a count, not to erase (`holds`).
        """
        there = self.files.get(entry.path.casefold())
        return (
            there is not None
            and there.ends is not None
            and there.stat.same(Stat(entry.size, entry.mtime_ns))
        )

    def holds(self, entry: JournalEntry) -> bool:
        """Tell whether the target held this very file: its bytes compared too.

        Args:
            entry: Its journal entry; the file is read in the quarantine.

        Returns:
            True when the last push read the same ends there; False when unsure.
        """
        if entry.quarantine is None or not self.lists(entry):
            return False
        try:
            mine = partial_digest(Path(entry.quarantine))
        except OSError:
            return False
        return mine == self.files[entry.path.casefold()].ends

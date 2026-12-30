r"""Where the last push and the last backup are read from (0689).

`mh push` journals its renames and copies in `/journal` (`push_journal`): the newest
push run, whether it ended (nothing left `pending`) and the Windows path of its target
are read from there, through the facts `run_book` keeps. `mh backup` writes to
`/backups`, mounted for that command only: it leaves a note in `/cache`
(`BACKUP_NOTE`) with the archive's Windows path, so the home page can tell when it
ran and whether the archive is off this PC; its copy on the NAS has a note of its own,
written once read back (`backup_sent`, 0700).
"""

from __future__ import annotations

import json
import re
from dataclasses import dataclass
from datetime import datetime
from pathlib import PureWindowsPath
from typing import TYPE_CHECKING, Final

from media_hygiene.actions.run_stamps import run_started
from media_hygiene.paths.mount_kind import MountKind
from media_hygiene.services.backup_sent import last_sent

if TYPE_CHECKING:
    from collections.abc import Sequence
    from pathlib import Path

    from media_hygiene.services.backup_sent import SentBackup
    from media_hygiene.services.nas_cover import NasCover
    from media_hygiene.services.run_facts import RunFacts
    from media_hygiene.services.runtime import Runtime

BACKUP_NOTE: Final = "backup-made.json"
_UNC: Final = "\\\\"
_SYSTEM_DRIVE: Final = "c"
_DRIVE: Final = re.compile(r"^([A-Za-z]):")


@dataclass(frozen=True, slots=True)
class LastPush:
    """The newest `mh push` run of the journal."""

    started: datetime
    complete: bool  # every rename of it `done`
    host: str | None  # a Windows path in the target; None: nothing copied nor moved
    run_id: str = ""


@dataclass(frozen=True, slots=True)
class LastBackup:
    """The newest `mh backup`, as its note says."""

    made: datetime
    host: str  # the archive, as Windows sees it
    sent: SentBackup | None = None  # its copy in another folder, read back (0700)

    @property
    def away(self) -> str | None:
        """Where this very archive is off this PC.

        Returns:
            The folder of its copy, or the archive itself; None when neither is: never
            copied, or the note is of an older backup.
        """
        if off_pc(self.host):
            return self.host
        sent = self.sent
        if sent is None or sent.archive != PureWindowsPath(self.host).name:
            return None
        return sent.folder if sent.at >= self.made and off_pc(sent.folder) else None


def off_pc(host: str | None) -> bool | None:
    r"""Tell whether a Windows path is off this PC's system disk.

    Args:
        host: `\\NAS\share\…`, `E:\…`, `C:\…`, or None.

    Returns:
        True for a share or another drive than `C:`, False for `C:`, None when
        the path says nothing (unknown, or a Linux path).
    """
    if not host:
        return None
    if host.startswith(_UNC):
        return True
    drive = _DRIVE.match(host)
    if drive is None:
        return None
    return drive.group(1).lower() != _SYSTEM_DRIVE


def last_push(runs: Sequence[RunFacts]) -> LastPush | None:
    """Find the newest push run of the journal.

    Args:
        runs: Every run's facts, newest first (`run_book`).

    Returns:
        It; None when `mh push` never left a journal.
    """
    for facts in runs:
        if facts.push is not None:
            return LastPush(
                run_started(facts.run_id),
                facts.push.complete,
                facts.push.host,
                facts.run_id,
            )
    return None


def proven_push(journaled: LastPush | None, cover: NasCover) -> LastPush | None:
    """The newest push, one that found nothing to copy included: it leaves no journal.

    Args:
        journaled: The newest push of the journal.
        cover: The listing the last push kept of its target, in use.

    Returns:
        The journal's, unless a later run listed the target and found it up to date.
    """
    if cover.made is None:
        return journaled
    if journaled is not None and (
        cover.run_id == journaled.run_id or cover.made <= journaled.started
    ):
        return journaled
    return LastPush(cover.made, complete=True, host=cover.target, run_id=cover.run_id)


def note_backup(runtime: Runtime, host: str) -> None:
    """Leave the note of a backup just written and read back, in `/cache`.

    Args:
        runtime: Settings and mount points.
        host: The archive, as Windows sees it.
    """
    if not runtime.persistent(MountKind.CACHE):
        return
    note = {"made": datetime.now().astimezone().isoformat(), "host": host}
    path = runtime.locations.cache_dir / BACKUP_NOTE
    draft = path.with_suffix(".part")
    draft.write_text(json.dumps(note), "utf-8")
    draft.replace(path)


def last_backup(cache_dir: Path) -> LastBackup | None:
    """Read the note of the newest backup.

    Args:
        cache_dir: Cache mount point.

    Returns:
        It; None when no backup left a note, or the note does not read.
    """
    try:
        note = json.loads((cache_dir / BACKUP_NOTE).read_text("utf-8"))
        return LastBackup(
            datetime.fromisoformat(note["made"]),
            str(note["host"]),
            last_sent(cache_dir),
        )
    except OSError, ValueError, KeyError, TypeError:
        return None

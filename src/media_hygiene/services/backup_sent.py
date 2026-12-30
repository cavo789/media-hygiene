"""The note of the archives' copy off this PC, once Windows read it back (0700).

`mh backup` copies its archives to `<push target>/.mh-backups` (or `--to`), from
Windows (`mh_backup.ps1.j2`), which then lists that folder again and hashes the newest
archive there. Those lines come here on stdin, `<name> <size> <SHA-256 or empty>`
separated by tabs; they are compared with the archives of `/backups`, and only then is
`/cache/backup-sent.json` written. A copy that failed, or a later backup never copied,
leaves the note older than the last backup: the card is amber again.
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from datetime import datetime
from typing import TYPE_CHECKING, Final

from media_hygiene.errors import MountError
from media_hygiene.i18n import _
from media_hygiene.paths.mount_kind import MountKind
from media_hygiene.services.backup_archive import digest
from media_hygiene.services.cache_backup import archives

if TYPE_CHECKING:
    from collections.abc import Sequence
    from pathlib import Path

    from media_hygiene.services.runtime import Runtime

SENT_NOTE: Final = "backup-sent.json"
_FIELDS: Final = 3


@dataclass(frozen=True, slots=True)
class SentBackup:
    """The newest archive's copy in another folder, read back."""

    at: datetime
    folder: str  # as Windows writes it
    archive: str  # its name
    count: int  # the archives found there


def note_sent(runtime: Runtime, folder: str, lines: Sequence[str]) -> SentBackup:
    """Check what Windows read back, then write the note and read it.

    Args:
        runtime: Settings and mount points.
        folder: Where the archives were copied, as Windows writes it.
        lines: The archives found there: name, size, SHA-256 of the newest.

    Returns:
        The note, read from the disk.

    Raises:
        MountError: An archive is missing there or differs, or `/cache` is not kept.
    """
    if not runtime.persistent(MountKind.CACHE):
        raise MountError(_("No cache mount: the copy of the backup is not noted."))
    here = archives(runtime.locations.backups_dir)
    there = _read(lines)
    if not here or not _proven(here, there):
        raise MountError(
            _("The copy in {folder} is not the backup of this PC.").format(
                folder=folder
            )
        )
    note = {
        "at": datetime.now().astimezone().isoformat(),
        "folder": folder,
        "archive": here[-1].name,
        "count": len(there),
    }
    path = runtime.locations.cache_dir / SENT_NOTE
    draft = path.with_suffix(".part")
    try:
        draft.write_text(json.dumps(note), "utf-8")
        draft.replace(path)
    except OSError as exc:
        raise MountError(
            _("The cache cannot be written: the copy of the backup is not noted.")
        ) from exc
    kept = last_sent(runtime.locations.cache_dir)
    if kept is None or kept.archive != here[-1].name:
        raise MountError(
            _("The cache cannot be written: the copy of the backup is not noted.")
        )
    return kept


def last_sent(cache_dir: Path) -> SentBackup | None:
    """Read the note.

    Args:
        cache_dir: Cache mount point.

    Returns:
        It; None when no copy was proven, or the note does not read.
    """
    try:
        note = json.loads((cache_dir / SENT_NOTE).read_text("utf-8"))
        return SentBackup(
            datetime.fromisoformat(note["at"]),
            str(note["folder"]),
            str(note["archive"]),
            int(note["count"]),
        )
    except OSError, ValueError, KeyError, TypeError:
        return None


def _read(lines: Sequence[str]) -> dict[str, tuple[int, str]]:
    """Read the lines of Windows.

    Args:
        lines: Them.

    Returns:
        The size and the digest (or an empty text) by name; a line not understood is
        left out.
    """
    found: dict[str, tuple[int, str]] = {}
    for line in lines:
        fields = line.lstrip("\ufeff").rstrip("\r\n").split("\t")
        if len(fields) == _FIELDS and fields[1].isdecimal():
            found[fields[0]] = (int(fields[1]), fields[2].strip().lower())
    return found


def _proven(here: Sequence[Path], there: dict[str, tuple[int, str]]) -> bool:
    """Tell whether every archive of this PC is there, the newest byte for byte.

    Args:
        here: The archives of this PC, oldest first.
        there: What Windows read in the other folder.

    Returns:
        True when they are.
    """
    if any(there.get(file.name, (-1, ""))[0] != file.stat().st_size for file in here):
        return False
    return there[here[-1].name][1] == digest(here[-1])

"""The copy of the archives off this PC, noted once proven (0700)."""

from __future__ import annotations

import os
from hashlib import sha256
from typing import TYPE_CHECKING

import pytest

from media_hygiene.cli.safety_lines import Level
from media_hygiene.cli.status_safety import safety_of
from media_hygiene.errors import MountError
from media_hygiene.paths.mount_kind import MountKind
from media_hygiene.services.backup_sent import SENT_NOTE, last_sent, note_sent
from media_hygiene.services.safety_records import note_backup
from media_hygiene.services.status import read_status
from tests.support.runtime import make_locations, make_runtime

if TYPE_CHECKING:
    from pathlib import Path

    from media_hygiene.services.runtime import Runtime

NAS = r"\\NAS\backup_photos\.mh-backups"


def _backup(runtime: Runtime, number: int) -> Path:
    """An archive of `mh backup` on this PC, and its note."""
    name = f"mh-backup-2026123{number}-100000.zip"
    archive = runtime.locations.backups_dir / name
    archive.parent.mkdir(exist_ok=True)
    archive.write_bytes(f"archive {number}".encode())
    os.utime(archive, (number, number))
    note_backup(runtime, rf"C:\Users\me\media-hygiene\backups\{name}")
    return archive


def _lines(*archives: Path) -> list[str]:
    """What Windows reads back: the newest archive hashed, the last one here."""
    lines = [f"{one.name}\t{one.stat().st_size}\t" for one in archives]
    digest = sha256(archives[-1].read_bytes()).hexdigest().upper()
    return [*lines[:-1], lines[-1] + digest]


def _level(runtime: Runtime) -> Level:
    """The card's line on the tool's memory."""
    return safety_of(runtime, read_status(runtime))[2].level


@pytest.fixture
def runtime(tmp_path: Path) -> Runtime:
    """Persistent mounts, nothing in them."""
    return make_runtime(make_locations(tmp_path))


def test_green_once_the_copy_is_proven_amber_after_the_next_backup(
    runtime: Runtime,
) -> None:
    """The archive alone stays on the PC; its proven copy makes the line green."""
    first = _backup(runtime, 1)
    assert _level(runtime) is Level.WARN
    sent = note_sent(runtime, NAS, _lines(first))
    assert (sent.folder, sent.archive, sent.count) == (NAS, first.name, 1)
    line = safety_of(runtime, read_status(runtime))[2]
    assert line.level is Level.GOOD
    assert NAS in line.sub
    second = _backup(runtime, 2)  # not copied: the NAS was off
    assert _level(runtime) is Level.WARN
    note_sent(runtime, NAS, _lines(first, second))
    assert _level(runtime) is Level.GOOD


def test_a_copy_on_the_same_disk_stays_amber(runtime: Runtime) -> None:
    """`--to` a folder of `C:` is no copy off this PC."""
    note_sent(runtime, r"C:\Copies", _lines(_backup(runtime, 1)))
    assert _level(runtime) is Level.WARN


@pytest.mark.parametrize("name", ["missing", "cut", "other bytes", "not hashed"])
def test_a_copy_not_proven_leaves_no_note(runtime: Runtime, name: str) -> None:
    """An archive missing there, cut, of other bytes, or that could not be read."""
    first, second = _backup(runtime, 1), _backup(runtime, 2)
    lines = _lines(first, second)
    head, size, digest = lines[1].split("\t")
    wrong = {
        "missing": lines[1:],
        "cut": [lines[0], f"{head}\t{int(size) - 1}\t{digest}"],
        "other bytes": [lines[0], f"{head}\t{size}\t{digest[::-1]}"],
        "not hashed": [lines[0], f"{head}\t{size}\t"],
    }[name]
    with pytest.raises(MountError, match="is not the backup of this PC"):
        note_sent(runtime, NAS, wrong)
    assert last_sent(runtime.locations.cache_dir) is None
    assert _level(runtime) is Level.WARN


def test_a_cache_not_kept_or_not_writable_is_said(
    runtime: Runtime, tmp_path: Path
) -> None:
    """No note without a place that lasts, and never a claim it was written."""
    lines = _lines(_backup(runtime, 1))
    (runtime.locations.cache_dir / SENT_NOTE).with_suffix(".part").mkdir()
    with pytest.raises(MountError, match="cannot be written"):
        note_sent(runtime, NAS, lines)
    other = make_runtime(make_locations(tmp_path / "x", MountKind.CACHE))
    with pytest.raises(MountError, match="No cache mount"):
        note_sent(other, NAS, lines)

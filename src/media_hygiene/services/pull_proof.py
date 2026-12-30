"""The proof of `mh pull`: each copy hashed before it takes its place (0436).

The container hashes each copy in its waiting folder: its SHA-256 must be the one the
index knew of that file, else the one of the target's file, read again. Only then is the
digest journaled and Windows told to rename the copy to its place; `done` is written
once the file is seen there. The target is never written.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import TYPE_CHECKING

from media_hygiene.actions.journal import JournalWriter, latest_states, read_journal
from media_hygiene.actions.kinds import Phase, Status
from media_hygiene.plan.push_entries import Stat
from media_hygiene.scan.hashing import full_digest
from media_hygiene.services.pull_journal import append_pending
from media_hygiene.services.pull_lines import drop_line, placed_line
from media_hygiene.services.pull_moved import known_digests
from media_hygiene.services.pull_paths import folder_of, stage_path

if TYPE_CHECKING:
    from media_hygiene.actions.journal import JournalEntry
    from media_hygiene.services.pull_journal import PullJob


@dataclass(frozen=True, slots=True)
class PullProof:
    """What a run put back, read from the disk."""

    run_id: str
    copied: int
    copied_bytes: int
    failed: tuple[str, ...]  # their places, as Windows writes them


def prove_pull(job: PullJob) -> list[str]:
    """Hash each waiting copy; tell Windows which to place, which to erase.

    Args:
        job: The run, its copies made in the waiting folders.

    Returns:
        The `place` and `drop` lines; the digests of those to place are journaled.
    """
    known = known_digests(job.runtime)
    proven: list[JournalEntry] = []
    lines: list[str] = []
    for entry in _pending(job):
        source = Path(entry.keeper or "")
        path = source.relative_to(job.target.point).as_posix()
        folder = folder_of(job.folders, path)
        waiting = folder.point / stage_path(folder, path)
        if not waiting.is_file():
            continue  # robocopy failed: `done` names it
        expected = known.digest(Path(entry.path), Stat(entry.size, entry.mtime_ns))
        digest = _proven(waiting, source, expected)
        if digest is None:
            lines.append(drop_line(folder, path))
            continue
        proven.append(entry.model_copy(update={"sha256": digest}))
        lines.append(placed_line(folder, path))
    append_pending(job.journal, proven)
    return lines


def close_pull(job: PullJob) -> PullProof:
    """Write `done` each copy seen at its place, and name the others.

    Args:
        job: The run, its proven copies placed by Windows.

    Returns:
        What the run put back.
    """
    made: list[JournalEntry] = []
    failed: list[str] = []
    for entry in _pending(job):
        path = Path(entry.keeper or "").relative_to(job.target.point).as_posix()
        folder = folder_of(job.folders, path)
        waiting = folder.point / stage_path(folder, path)
        if entry.sha256 is not None and not waiting.exists() and _placed(entry):
            made.append(entry)
        else:
            failed.append(entry.host_path)
    with JournalWriter.open(job.journal) as journal:
        for entry in made:
            journal.record(entry.as_done())
    size = sum(entry.size for entry in made)
    return PullProof(job.run_id, len(made), size, tuple(failed))


def _pending(job: PullJob) -> list[JournalEntry]:
    """The copies of the run not `done` yet.

    Args:
        job: The run.

    Returns:
        Their latest entries, in order.
    """
    latest = latest_states(read_journal(job.journal), Phase.PULL)
    return [entry for entry in latest.values() if entry.status is Status.PENDING]


def _proven(waiting: Path, source: Path, expected: str | None) -> str | None:
    """Hash a waiting copy and compare it with its source.

    Args:
        waiting: The copy.
        source: The target's file.
        expected: The SHA-256 the index knew of the file; None: unknown.

    Returns:
        The digest of both; None when they differ or one cannot be read.
    """
    try:
        digest = full_digest(waiting)
        same = digest == expected or digest == full_digest(source)
    except OSError:
        return None
    return digest if same else None


def _placed(entry: JournalEntry) -> bool:
    """Tell whether a copy is at its place, the size and date of its source.

    Args:
        entry: The copy.

    Returns:
        True when it is.
    """
    try:
        found = Path(entry.path).stat()
    except OSError:
        return False
    now = Stat(found.st_size, found.st_mtime_ns)
    return now.same(Stat(entry.size, entry.mtime_ns))

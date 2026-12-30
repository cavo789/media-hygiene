"""The journal of `mh pull`, written ahead (0436).

A run of kind `pull`: each copy is `pending` before Windows makes it, in a waiting
folder beside the photos; `pull_proof` then proves it, and `undo <run>` removes it while
it still holds the bytes proven (`actions/copy_in_undo`).
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING

from media_hygiene.actions.group_commit import GroupCommit
from media_hygiene.actions.journal import JournalEntry, journal_file
from media_hygiene.actions.kinds import ActionKind, Phase, Status
from media_hygiene.actions.runs import RUN_ID_PATTERN
from media_hygiene.errors import JournalError
from media_hygiene.i18n import _
from media_hygiene.services.pull_paths import place_of

if TYPE_CHECKING:
    from collections.abc import Iterable, Sequence
    from pathlib import Path

    from media_hygiene.services.pull_lines import ReadPull
    from media_hygiene.services.pull_place import PullFolder
    from media_hygiene.services.push_place import Target
    from media_hygiene.services.runtime import Runtime


@dataclass(frozen=True, slots=True)
class PullJob:
    """A run of `mh pull`: where it copies from, and to."""

    runtime: Runtime
    target: Target
    folders: Sequence[PullFolder]
    run_id: str

    @property
    def journal(self) -> Path:
        """The run's journal, its identifier checked.

        Returns:
            Its path.

        Raises:
            JournalError: The identifier is not one of a run.
        """
        if RUN_ID_PATTERN.fullmatch(self.run_id) is None:
            raise JournalError(_("Unknown run {run_id}.").format(run_id=self.run_id))
        return journal_file(self.runtime.locations.journal_dir, self.run_id)


def record_pull(job: PullJob, plan: ReadPull) -> None:
    """Write each copy `pending`, on the disk before Windows makes it.

    Args:
        job: The run; its journal must not exist yet.
        plan: The copies.

    Raises:
        JournalError: The run was started already.
    """
    if job.journal.exists():
        raise JournalError(
            _("The run {run_id} was started already.").format(run_id=job.run_id)
        )
    job.journal.parent.mkdir(parents=True, exist_ok=True)
    entries: list[JournalEntry] = []
    for seq, copy in enumerate(plan.copies, 1):
        place = place_of(job.folders, copy.path)
        entries.append(
            JournalEntry(
                seq=seq,
                phase=Phase.PULL,
                status=Status.PENDING,
                action=ActionKind.COPY_IN,
                path=str(place),
                host_path=job.runtime.mapper.to_host(place),
                size=copy.stat.size,
                mtime_ns=copy.stat.mtime_ns,
                keeper=str(job.target.point / copy.path),
            )
        )
    append_pending(job.journal, entries)


def append_pending(journal: Path, entries: Iterable[JournalEntry]) -> None:
    """Append entries and force them to the disk once, not one by one.

    A restore writes tens of thousands of them before the first copy.

    Args:
        journal: The run's journal.
        entries: Them, `pending`.
    """
    lines = GroupCommit(journal.open("a", encoding="utf-8"))
    for entry in entries:
        lines.append(entry.model_dump_json() + "\n")
    lines.close()  # syncs what was written

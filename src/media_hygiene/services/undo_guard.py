"""The guards of `undo`: what reversing a run needs, checked before anything changes.

`undo` acts like `clean` and `sort` (a persistent journal, no read-only folder), but
it moves nothing to the quarantine: it needs `/quarantine` only to bring back what a
run put there.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from media_hygiene.actions.journal import journal_file, read_journal
from media_hygiene.actions.kinds import Phase
from media_hygiene.actions.quarantine import QUARANTINED
from media_hygiene.actions.runs import run_phase
from media_hygiene.actions.undo import actions_to_undo
from media_hygiene.errors import JournalError, MountError
from media_hygiene.i18n import _, ngettext
from media_hygiene.paths.mount_kind import MountKind
from media_hygiene.services.acting import ensure_can_act
from media_hygiene.services.pull_undo import ensure_places_mounted
from media_hygiene.services.quarantines import refuse_unplugged

if TYPE_CHECKING:
    from collections.abc import Sequence

    from media_hygiene.services.runtime import Runtime


def ensure_undo_ready(runtime: Runtime, run_ids: Sequence[str]) -> None:
    """Refuse to undo runs that cannot be undone safely and completely.

    Args:
        runtime: Settings, mount points and output.
        run_ids: The runs about to be undone.

    Raises:
        MountError: The journal is not persistent, a folder is read-only, a mount point
            is not writable, or a run has files in a quarantine that is not mounted
            (`/quarantine`, or the one of a drive), or `mh pull` put files in a
            folder that is not mounted.
        JournalError: A run deleted files from a phone (0248): nothing puts a file
            back on a phone; or a run of `mh push` (0264): Windows undoes it.
    """
    for run_id in run_ids:
        entries = read_journal(journal_file(runtime.locations.journal_dir, run_id))
        if run_phase(entries) is Phase.PUSH:
            raise JournalError(
                _(
                    "The run {run_id} changed a backup folder, which Windows writes: "
                    "undo cannot reach it from here. Nothing was changed."
                ).format(run_id=run_id),
                _("Type mh push --undo {run_id} in Windows PowerShell.").format(
                    run_id=run_id
                ),
            )
        if run_phase(entries) is Phase.PHONE:
            raise JournalError(
                _(
                    "The run {run_id} deleted files from a phone: undo cannot put "
                    "them back on it. Nothing was changed."
                ).format(run_id=run_id),
                _(
                    "Each one was first proven on the PC by its content: in your "
                    "library, in the folder of the import, or set aside before."
                ),
            )
        if run_phase(entries) is Phase.PULL:
            ensure_places_mounted(runtime, entries)
    ensure_can_act(runtime, Phase.UNDO.value)
    refuse_unplugged(runtime, run_ids)
    if runtime.persistent(MountKind.QUARANTINE):
        return
    for run_id in run_ids:
        count = quarantined_count(runtime, run_id)
        if count:
            raise MountError(
                ngettext(
                    "The run {run_id} moved {count} file to /quarantine, which is "
                    "not mounted: nothing was changed.",
                    "The run {run_id} moved {count} files to /quarantine, which is "
                    "not mounted: nothing was changed.",
                    count,
                ).format(run_id=run_id, count=count),
                _(
                    'Mount the same quarantine folder as for that run: -v "<folder>:'
                    '/quarantine".'
                ),
            )


def quarantined_count(runtime: Runtime, run_id: str) -> int:
    """Count the files of a run still waiting in the quarantine for their undo.

    Args:
        runtime: Settings, mount points and output.
        run_id: An existing run.

    Returns:
        How many of its actions not undone yet are quarantine moves.
    """
    entries = read_journal(journal_file(runtime.locations.journal_dir, run_id))
    return sum(entry.action in QUARANTINED for entry in actions_to_undo(entries))

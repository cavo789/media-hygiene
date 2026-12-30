"""The two steps of `mh pull --try` in the container: draw, then compare (0776)."""

from __future__ import annotations

from typing import TYPE_CHECKING

import typer

from media_hygiene.cli.cmd_push_flow import read_lines, write_lines
from media_hygiene.constants import ExitCode
from media_hygiene.errors import MountError
from media_hygiene.i18n import _, ngettext
from media_hygiene.paths.mount_kind import MountKind
from media_hygiene.services.pull_lines import PullStep, read_pull
from media_hygiene.services.restore_note import note_try
from media_hygiene.services.restore_try import compare, draw

if TYPE_CHECKING:
    from media_hygiene.services.restore_try import TryJob


def run_try(job: TryJob, step: PullStep) -> None:
    """Run one step of a restore tried.

    Args:
        job: The backup, the temporary folder.
        step: `try` or `tried`.

    Raises:
        MountError: No temporary folder was given, or no photo came to compare.
    """
    if not job.into:
        raise MountError(_("No temporary folder: nothing was tried."))
    if step is PullStep.TRY:
        lines = draw(job)
        job.runtime.output.info(
            ngettext(
                "{count} photo drawn at random in {target}, copied to a temporary "
                "folder: your photos and the backup are only read.",
                "{count} photos drawn at random in {target}, copied to a temporary "
                "folder: your photos and the backup are only read.",
                len(lines),
            ).format(count=len(lines), target=job.target.host)
        )
        write_lines(lines)
        return
    _tried(job)


def _tried(job: TryJob) -> None:
    """Compare the copies, note the try, say what the note holds.

    Args:
        job: The backup, the temporary folder.

    Raises:
        MountError: No photo came to compare.
        typer.Exit: A photo did not come back.
    """
    drawn = read_pull(read_lines()).copies
    if not drawn:
        raise MountError(_("No temporary folder: nothing was tried."))
    made, bad = compare(job, drawn)
    output = job.runtime.output
    if job.runtime.persistent(MountKind.CACHE):
        try:
            kept = note_try(job.runtime.locations.cache_dir, made)
        except OSError:
            kept = None
        if kept != made:
            output.warning(_("The result could not be kept: the card ignores it."))
    if not bad:
        output.success(
            _("{good} of {tried} photos came back, byte for byte (SHA-256).").format(
                good=made.good, tried=made.tried
            )
        )
        return
    output.error(
        _("Only {good} of {tried} photos came back. These did not:").format(
            good=made.good, tried=made.tried
        )
    )
    for host in bad:
        output.info(f"    {host}")
    output.next_step(_("check the disk of the backup, then mh push and mh pull --try."))
    raise typer.Exit(ExitCode.FAILURE)

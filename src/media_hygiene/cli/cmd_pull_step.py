r"""`media-hygiene pull-step`: the container's part of `mh pull` (0436).

Plumbing for `mh` only, hidden from `--help`, as `push-step` is. The steps, in order:
`folders` prints the folders to restore, for Windows to check their drives and mount
them; `plan` prints the copies; once the user agreed, `start` reads them back on stdin
and journals each one `pending`; Windows copies them into their waiting folders; `prove`
hashes them and prints which to place; Windows renames those; `done` journals what is at
its place. `try` and `tried` are those of `mh pull --try` (0776): nothing journaled.
Every message goes to stderr; the target and the photos are mounted read-only.
"""

# pylint: disable=import-outside-toplevel  # lazy: a step loads its code when it runs

from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING, Annotated

import typer

from media_hygiene.cli import folder_options
from media_hygiene.cli.cmd_push_flow import read_lines, write_lines
from media_hygiene.cli.context import runtime_of, user_errors
from media_hygiene.errors import MountError
from media_hygiene.i18n import _
from media_hygiene.paths.mount_kind import MountKind
from media_hygiene.services.pull_lines import PullStep

if TYPE_CHECKING:
    from media_hygiene.services.pull_journal import PullJob
    from media_hygiene.services.runtime import Runtime


@dataclass(frozen=True, slots=True)
class _Call:
    """The options of a step."""

    target: str
    folders: tuple[str, ...]
    run: str
    into: str


def pull_step_command(  # pylint: disable=too-many-arguments
    ctx: typer.Context,
    step: Annotated[
        PullStep,
        typer.Argument(
            help=_("folders, plan, start, prove, done, try or tried."),
            show_default=False,
        ),
    ],
    *,
    to: Annotated[
        str,
        typer.Option("--to", help=_("The backup folder."), show_default=False),
    ],
    folder: Annotated[
        list[str] | None,
        typer.Option("--folder", help=_("A folder to restore. Repeatable.")),
    ] = None,
    run: Annotated[
        str,
        typer.Option(
            "--run", help=_("The run, for prove and done."), show_default=False
        ),
    ] = "",
    into: Annotated[
        str,
        typer.Option(
            "--into",
            help=_("The temporary folder, for try and tried."),
            show_default=False,
        ),
    ] = "",
    backup: Annotated[list[str] | None, folder_options.kept_backup()] = None,
) -> None:
    """Run one step of mh pull in the container.

    Args:
        ctx: Typer context holding the runtime.
        step: The step.
        to: `--to`, the target of `mh push`.
        folder: `--folder` values.
        run: `--run`, the run to prove or close.
        into: `--into`, where a try copies.
        backup: `--backup` folders, never looked into for moved photos.
    """
    runtime = runtime_of(ctx).with_overrides(folder_options.backup_layer(backup))
    with user_errors(runtime.output):
        _run(runtime, step, _Call(to, tuple(folder or ()), run, into))


def _run(runtime: Runtime, step: PullStep, call: _Call) -> None:
    """Run one step.

    Args:
        runtime: Settings, mount points and output.
        step: The step.
        call: Its options.

    Raises:
        MountError: A step that journals without a journal mount.
    """
    from media_hygiene.services.pull_lines import folder_lines, read_pull
    from media_hygiene.services.pull_place import pull_folders
    from media_hygiene.services.push_sources import push_target

    if step is PullStep.PLAN:
        _plan(runtime, call)
        return
    target = push_target(runtime, call.target)
    if step in {PullStep.TRY, PullStep.TRIED}:
        from media_hygiene.cli.pull_try import run_try
        from media_hygiene.services.restore_try import TryJob

        run_try(TryJob(runtime, target, call.into), step)
        return
    folders = pull_folders(runtime, target, call.folders)
    if step is PullStep.FOLDERS:
        write_lines(folder_lines(folders))
        return
    if not runtime.persistent(MountKind.JOURNAL):
        raise MountError(_("No journal mount: nothing was changed."))
    from media_hygiene.services.pull_journal import PullJob, record_pull

    if step is PullStep.START:
        plan = read_pull(read_lines())
        record_pull(PullJob(runtime, target, folders, plan.run_id), plan)
        return
    _after(PullJob(runtime, target, folders, call.run), step)


def _plan(runtime: Runtime, call: _Call) -> None:
    """Compare, say the plan, print its lines.

    Args:
        runtime: Settings, mount points and output.
        call: The target, the folders.
    """
    from media_hygiene.console.pull_view import show_pull
    from media_hygiene.services.pull_lines import pull_lines
    from media_hygiene.services.pull_run import prepare_pull

    prepared = prepare_pull(runtime, call.target, call.folders)
    show_pull(runtime, prepared)
    write_lines(pull_lines(prepared))


def _after(job: PullJob, step: PullStep) -> None:
    """Prove the copies Windows made, or close the run once it placed them.

    Args:
        job: The run.
        step: `prove` or `done`.
    """
    from media_hygiene.console.pull_view import show_pulled
    from media_hygiene.services.pull_proof import close_pull, prove_pull

    if step is PullStep.PROVE:
        write_lines(prove_pull(job))
        return
    show_pulled(job.runtime.output, close_pull(job))

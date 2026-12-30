r"""`media-hygiene pull`: what `mh pull` would copy back from the backup (0436).

The copy itself is made by Windows (`mh pull`, `mh_pull.ps1.j2`), as for `push`. Run by
hand, this command only shows the plan: the backup and the photo folders are read,
nothing changes.
"""

# pylint: disable=import-outside-toplevel  # lazy: a command loads its code when it runs

from __future__ import annotations

from typing import Annotated

import typer

from media_hygiene.cli.context import runtime_of, user_errors
from media_hygiene.i18n import _

FROM_HELP = _(
    "The folder mh push filled, as Windows writes it (\\\\NAS\\backup_photos)."
)
FOLDER_HELP = _(
    "Only this photo folder (C:\\Photos). D/Photos=E:\\Photos puts the folder that was "
    "on D: back on E:. Repeatable."
)


def pull_command(
    ctx: typer.Context,
    *,
    source: Annotated[str, typer.Option("--from", help=FROM_HELP, show_default=False)],
    folder: Annotated[
        list[str] | None, typer.Option("--folder", help=FOLDER_HELP)
    ] = None,
) -> None:
    """Show what mh pull copies back from the backup; Windows copies it.

    Args:
        ctx: Typer context holding the runtime.
        source: `--from`, the target of `mh push`.
        folder: `--folder` values.
    """
    from media_hygiene.console.pull_view import show_pull
    from media_hygiene.services.pull_run import prepare_pull

    runtime = runtime_of(ctx)
    output = runtime.output
    output.info(_("🔒 Only read: your photos and the backup folder are not changed."))
    with user_errors(output):
        prepared = prepare_pull(runtime, source, folder or ())
        show_pull(runtime, prepared)
    if prepared.plan.copies:
        output.next_step(
            _(
                "in Windows PowerShell, type mh pull --from {target}: Windows copies."
            ).format(target=prepared.target.host)
        )

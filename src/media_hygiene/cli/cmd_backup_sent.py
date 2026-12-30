"""`media-hygiene backup-sent`: note the copy of the archives Windows read back (0700).

Plumbing for `mh backup` only, hidden from `--help`: the lines on stdin are what Windows
found in the other folder (`services/backup_sent`).
"""

# pylint: disable=import-outside-toplevel  # lazy: a command loads its code when it runs

from __future__ import annotations

from typing import Annotated

import typer

from media_hygiene.cli.cmd_push_flow import read_lines
from media_hygiene.cli.context import runtime_of, user_errors
from media_hygiene.i18n import _


def backup_sent_command(
    ctx: typer.Context,
    *,
    to: Annotated[
        str,
        typer.Option(
            "--to",
            help=_("The folder the archives were copied to."),
            show_default=False,
        ),
    ],
) -> None:
    """Check the copy of the archives, then note it for the home page.

    Args:
        ctx: Typer context holding the runtime.
        to: `--to`, that folder.
    """
    from media_hygiene.services.backup_sent import note_sent

    runtime = runtime_of(ctx)
    with user_errors(runtime.output):
        sent = note_sent(runtime, to, read_lines())
    runtime.output.success(
        _("{archive} is also in {folder}, read back (SHA-256).").format(
            archive=sent.archive, folder=sent.folder
        )
    )

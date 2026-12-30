"""Build the runtime of a command and turn domain errors into clean exits."""

from __future__ import annotations

from contextlib import contextmanager
from functools import partial
from typing import TYPE_CHECKING

import typer
from rich.markup import escape

from media_hygiene.cli.error_view import follow_up
from media_hygiene.cli.home_folders import home_folders
from media_hygiene.cli.safety import announce_read_only
from media_hygiene.config.loader import load_settings, write_default_config
from media_hygiene.config.people_missing import settings_warning
from media_hygiene.config.zone import apply_timezone
from media_hygiene.console.logs import configure_logging
from media_hygiene.console.output import Output, make_console
from media_hygiene.constants import ColorMode, ExitCode, Verbosity
from media_hygiene.errors import MediaHygieneError, PageClosed, WentHome
from media_hygiene.i18n import _
from media_hygiene.paths.locations import Locations
from media_hygiene.paths.mount_kind import MountKind
from media_hygiene.paths.mounts import MountTable
from media_hygiene.review.reach import register_away
from media_hygiene.review.shell_folders import register_folders
from media_hygiene.services.runtime import Runtime
from media_hygiene.services.whereabouts import Whereabouts
from media_hygiene.services.writable import writable_tip

if TYPE_CHECKING:
    from collections.abc import Iterator

    from media_hygiene.config.layers import Layer


@contextmanager
def user_errors(output: Output) -> Iterator[None]:
    """Print a domain error with its tip, then exit with a failure code.

    Args:
        output: Where to print.

    Yields:
        Control to the guarded block.

    Raises:
        typer.Exit: A domain error occurred, or the user left the page (0262, 0512).
    """
    try:
        yield
    except MediaHygieneError as exc:
        output.error(escape(exc.message))  # plain text: `[general]` is not markup
        follow_up(output, exc)
        raise typer.Exit(ExitCode.FAILURE) from exc
    except PageClosed as closed:
        output.info(_("The page's tab was closed: the page stopped."))
        raise typer.Exit(ExitCode.PAGE_CLOSED) from closed
    except WentHome as left:
        raise typer.Exit(ExitCode.GO_HOME) from left


def warn(output: Output, error: MediaHygieneError) -> None:
    """Show an error as a warning, with its tip: the run itself is over.

    Args:
        output: Where to print.
        error: The error.
    """
    output.warning(escape(error.message))
    follow_up(output, error)


def build_runtime(cli_layer: Layer, *, stderr: bool = False) -> Runtime:
    """Load the settings, set up the output and snapshot the mount table.

    Args:
        cli_layer: Global options typed on the command line.
        stderr: Print every message to the error stream: the command writes data
            to the output stream (the `launcher` script).

    Returns:
        The runtime of this invocation.
    """
    locations = Locations()
    with user_errors(Output(make_console(ColorMode.AUTO, stderr=stderr))):
        loaded = load_settings(locations, cli_layer)
    general = loaded.settings.general
    apply_timezone(general.timezone)
    output = Output(
        make_console(general.color, stderr=stderr),
        verbose=general.verbosity in {Verbosity.VERBOSE, Verbosity.DEBUG},
    )
    configure_logging(general.verbosity, output.console)
    if missing := settings_warning(loaded, locations.config_dir):
        output.warning(escape(missing))
    runtime = Runtime(loaded, locations, MountTable.current(), output, cli_layer)
    if runtime.persistent(MountKind.CONFIG):
        _create_default_config(runtime)
    register_away(Whereabouts(runtime))  # a disk unplugged, a NAS asleep (0787, 0789)
    register_folders(
        partial(home_folders, runtime)
    )  # the frame's *Your folders* (0579)
    return runtime


def _create_default_config(runtime: Runtime) -> None:
    """Create the commented `config.toml` on the first run, or say why it cannot.

    The settings are loaded already: the command runs on without the file.

    Args:
        runtime: The runtime of this invocation.
    """
    locations, output = runtime.locations, runtime.output
    try:
        created = write_default_config(
            locations.config_file, runtime.settings.general.locale
        )
    except OSError:
        output.warning(
            _("No config.toml created: the container cannot write to {folder}.").format(
                folder=runtime.mapper.to_host(locations.config_dir),
            ),
        )
        output.tip(writable_tip((locations.config_dir,)))
        return
    if created:
        output.tip(
            _("A commented configuration file was created: {path}.").format(
                path=runtime.mapper.to_host(locations.config_file),
            ),
        )


def runtime_of(ctx: typer.Context) -> Runtime:
    """Return the runtime the root callback stored in the Typer context.

    Every command calls it first: a command reading the photos says it leaves them
    untouched, and its closing advice (next step, best tips) then an empty line are
    scheduled after the command's last message, before the shell prompt comes back
    (`--help` never reaches a command, so its output is left as is).

    Args:
        ctx: Typer context of the running command.

    Returns:
        The runtime.

    Raises:
        TypeError: The root callback did not run (programming error).
    """
    runtime = ctx.obj
    if not isinstance(runtime, Runtime):
        raise TypeError(type(runtime).__name__)
    ctx.call_on_close(runtime.output.finish)
    announce_read_only(runtime, ctx.info_name)
    return runtime

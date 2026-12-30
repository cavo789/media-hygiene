"""The root callback: global options, loaded before any command runs."""

from __future__ import annotations

from importlib.metadata import version as package_version
from typing import Annotated

import typer

from media_hygiene.cli import options
from media_hygiene.cli.context import build_runtime
from media_hygiene.cli.safety import DATA_COMMANDS
from media_hygiene.constants import ColorMode, Locale, Verbosity
from media_hygiene.paths.locations import Locations
from media_hygiene.services.launcher_stamp import say_stamp
from media_hygiene.services.step_stop import listen_for_stop

_DISTRIBUTION = "media-hygiene"


def print_version(value: bool) -> None:  # noqa: FBT001 - Typer callback signature
    """Print the version and stop, when `--version` is given.

    Args:
        value: Whether `--version` was given.

    Raises:
        typer.Exit: Always, once the version is printed.
    """
    if not value:
        return
    typer.echo(f"media-hygiene {package_version(_DISTRIBUTION)}")
    raise typer.Exit


def root_callback(  # pylint: disable=too-many-arguments
    ctx: typer.Context,
    *,
    locale: Annotated[Locale | None, options.locale()] = None,
    verbosity: Annotated[Verbosity | None, options.verbosity()] = None,
    color: Annotated[ColorMode | None, options.color()] = None,
    _version: Annotated[bool, options.version(print_version)] = False,
) -> None:
    """Load the settings shared by every command.

    Args:
        ctx: Typer context, receiving the runtime.
        locale: `--locale` override.
        verbosity: `--verbosity` override.
        color: `--color` override.
    """
    if ctx.resilient_parsing:
        return
    given = {"locale": locale, "verbosity": verbosity, "color": color}
    general: dict[str, object] = {key: value for key, value in given.items() if value}
    data = ctx.invoked_subcommand in DATA_COMMANDS
    listen_for_stop(Locations().reports_dir)  # started from the page (0586)
    ctx.obj = build_runtime({"general": general} if general else {}, stderr=data)
    # An `mh` written by another image says so, never for the output `mh` reads (0290).
    if not data and (line := say_stamp()):
        ctx.obj.output.warning(line)

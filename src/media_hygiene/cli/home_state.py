"""What the home page shows, from the same sources as `status` and `mh menu`.

The actions are those of the menu, numbered alike: the number a button sends is the
one `mh` runs. The reports and their previews are read from the reports folder;
nothing else is read, nothing is scanned.
"""

from __future__ import annotations

import os
from dataclasses import replace
from importlib.metadata import version
from typing import TYPE_CHECKING, Final

from media_hygiene.cli.home_actions import home_actions, home_next
from media_hygiene.cli.home_confirm import with_asks
from media_hygiene.cli.home_cycle import CycleFacts, home_spaces
from media_hygiene.cli.home_favourites import (
    SUGGESTED,
    read_favourites,
    shown_favourites,
)
from media_hygiene.cli.home_findings import home_findings
from media_hygiene.cli.home_folders import home_folders
from media_hygiene.cli.home_forget import with_forget_names
from media_hygiene.cli.home_pending import home_pending
from media_hygiene.cli.home_reports import latest_reports
from media_hygiene.cli.home_runs import home_quarantine, home_undo, home_update
from media_hygiene.cli.home_tile_order import arranged, read_tiles
from media_hygiene.cli.home_tiles import home_tiles
from media_hygiene.cli.menu_catalog_share import TV_HELP
from media_hygiene.cli.menu_entry import Doc
from media_hygiene.cli.menu_steps import build_menu, full_catalog
from media_hygiene.cli.status_step import next_step
from media_hygiene.cli.status_view import status_lines
from media_hygiene.constants import APP_NAME, REPORT_INDEX_FILE_NAME, Locale
from media_hygiene.docs.served import served_index, served_url
from media_hygiene.i18n import _
from media_hygiene.paths.mount_kind import MountKind
from media_hygiene.review.home_parts import HomeLink
from media_hygiene.review.home_views import REPORTS_PREFIX, HomeState
from media_hygiene.services.launcher_host import windows_menu
from media_hygiene.services.launcher_stamp import say_stamp
from media_hygiene.services.next_command import LAUNCHER_PHOTOS_VARIABLE
from media_hygiene.services.status import read_status

if TYPE_CHECKING:
    from pathlib import Path

    from media_hygiene.cli.menu_steps import Menu
    from media_hygiene.services.runtime import Runtime


# Between two folders of LAUNCHER_PHOTOS_VARIABLE: no Windows name holds it (mh.ps1).
_SEPARATOR: Final = "|"
_DOCS_HOME: Final = Doc("")  # the documentation's home


def home_state(runtime: Runtime) -> HomeState:
    """Read the tool folders, as `status` and `mh menu` do, into the home page's state.

    Args:
        runtime: Settings, mount points and output.

    Returns:
        The state.
    """
    status = read_status(runtime)
    purge_days = runtime.settings.clean.purge_hint_days
    menu = build_menu(status, purge_days, windows=windows_menu())
    page = with_forget_names(_on_page(menu), runtime.locations.config_file)
    areas = full_catalog().areas
    update = home_update(runtime, menu)
    reports = _reports_dir(runtime)
    pending = home_pending(reports)
    actions = with_asks(home_actions(page), status, pending)
    known = {action.name for action in actions}
    starred = shown_favourites(read_favourites(runtime.locations.config_file), known)
    config = runtime.locations.config_file
    tiles, hidden = arranged(home_tiles(status), read_tiles(config))
    return HomeState(
        version=version(APP_NAME),
        lines=status_lines(status),
        spaces=home_spaces(areas, CycleFacts(status, page, newer=update is not None)),
        actions=actions,
        docs=HomeLink(
            url=served_url(_DOCS_HOME), url_en=served_url(_DOCS_HOME, Locale.EN)
        ),
        tv_help=served_url(TV_HELP),
        docs_index=served_index(),
        given=_given(),
        proposed=home_next(page, next_step(status, purge_days), areas),
        tiles=tiles,
        hidden_tiles=hidden,
        findings=home_findings(status, backups=bool(runtime.settings.folders.backups)),
        folders=home_folders(runtime),
        quarantine=home_quarantine(status),
        undo=home_undo(status, menu),
        reports=latest_reports(status.reports) if reports else (),
        index=f"{REPORTS_PREFIX}{REPORT_INDEX_FILE_NAME}"
        if reports and (reports / REPORT_INDEX_FILE_NAME).is_file()
        else None,
        update=update,
        stale=say_stamp(),
        windows=windows_menu(),
        ai=bool(runtime.settings.classify.ai.model),
        favourites=starred or shown_favourites(SUGGESTED, known),
        suggested=not starred,
        family_title=runtime.settings.home.family_title,
        pending=pending,
    )


def _on_page(menu: Menu) -> Menu:
    """The menu without the steps the page already shows (0504): `mh menu` keeps them.

    Args:
        menu: Every action, numbered.

    Returns:
        The same numbers, the steps marked `web=False` left out.
    """
    steps = tuple(line for line in menu.steps if line.step.web)
    proposed = menu.proposed if menu.proposed in steps else None
    return replace(menu, steps=steps, proposed=proposed)


def _reports_dir(runtime: Runtime) -> Path | None:
    """The reports folder, when it is mounted.

    Args:
        runtime: Settings, mount points and output.

    Returns:
        It, or None.
    """
    reports = runtime.locations.reports_dir
    mounted = runtime.persistent(MountKind.REPORTS) and reports.is_dir()
    return reports if mounted else None


def _given() -> tuple[str, ...]:
    """The folders `mh` gave this page with --photos, a right-click's (TODO 0258).

    Returns:
        One line per folder; none when `mh` gave none.
    """
    folders = os.environ.get(LAUNCHER_PHOTOS_VARIABLE, "").split(_SEPARATOR)
    text = _("This page also analyses: {folder}")
    return tuple(text.format(folder=folder) for folder in folders if folder)

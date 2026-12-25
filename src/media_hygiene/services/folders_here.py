"""`/console/folders/`: the folders of `mh`, each found or not, in the page (0813).

`mh folders` runs on the host: the page shows the list `mh` handed (`folders_handed`),
read again each time, with the moment `mh` checked it. Typed in a terminal, nothing
changes. Without a list, or with one it cannot read, the page says so and what to do.
"""

from __future__ import annotations

from typing import TYPE_CHECKING, Final

from media_hygiene.cli.status_view import when
from media_hygiene.i18n import _
from media_hygiene.i18n.templates import translated_environment
from media_hygiene.review.page_header import headed_page
from media_hygiene.services.folders_handed import FolderState, read_handed

if TYPE_CHECKING:
    from media_hygiene.services.folders_handed import HandedFolders
    from media_hygiene.services.runtime import Runtime

PAGE_TEMPLATE: Final = "console_folders.html.j2"
_TEMPLATES: Final = "media_hygiene.review"
_FINE: Final = frozenset({FolderState.FOUND, FolderState.ANSWERS, FolderState.UNBORN})


def folders_page(runtime: Runtime) -> bytes:
    """Render the page: each folder and its state, or why there is no list.

    Args:
        runtime: Settings, mount points and output.

    Returns:
        The page, in the language in use.
    """
    handed: HandedFolders | None = None
    unreadable = False
    try:
        handed = read_handed(runtime.locations.cache_dir)
    except OSError, ValueError:
        unreadable = True
    values = {
        "handed": handed,
        "unreadable": unreadable,
        "checked": when(handed.checked) if handed else "",
        "states": _states(),
        "fine": _FINE,
    }
    environment = translated_environment(_TEMPLATES, escaped=("html", "j2"))
    return headed_page(environment, PAGE_TEMPLATE, values)


def _states() -> dict[FolderState, str]:
    """Each state in the words of `mh folders`.

    Returns:
        Them, translated.
    """
    return {
        FolderState.FOUND: _("found"),
        FolderState.ABSENT: _("not found: is its disk plugged in?"),
        FolderState.UNBORN: _("not created yet: the first clean creates it"),
        FolderState.ANSWERS: _("the NAS answered"),
        FolderState.SILENT: _(
            "the NAS did not answer, or refused the password (powered off?)"
        ),
    }

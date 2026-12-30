r"""What `mh.ps1` needs for what comes and goes while the home page runs (0787-0790).

- A NAS off when the home server started is asked every `NAS_EVERY_S` on the port of
  SMB, without waiting; once it answers, the server starts again with it.
- `mh eject E:` and the page's button: a USB stick let go. `mh` never ejects it by
  itself (`InvokeVerb` is not used, 0257): Windows does, on the user's click.
- A page typed in another window while the home page runs opens in the browser on that
  very server (`OPENED_THERE`), instead of being refused.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Final

from media_hygiene.i18n import _
from media_hygiene.review.home_eject_api import EJECT_PATH
from media_hygiene.review.respond import RUN_HEADER
from media_hygiene.review.step_watch import SERVED_HERE
from media_hygiene.services.eject_state import EJECT_FILE, EjectState
from media_hygiene.services.launcher_menu import shell_safe
from media_hygiene.services.launcher_phone_say import say

NAS_EVERY_S: Final = 60
# The home server stopped, its drive released: 2 to 3 s (estimated, 0359), a slow PC's.
ASKED_WAIT_S: Final = 45
# The time to click Windows' *Eject*: then `mh eject` gives the prompt back.
GONE_WAIT_S: Final = 120


@dataclass(frozen=True, slots=True)
class EjectTexts:  # pylint: disable=too-many-instance-attributes  # one per message
    """The messages, ready to sit inside double quotes; `${drive}` holds `E`."""

    usage: str
    absent: str
    fixed: str
    tools: str
    used: str
    busy: str
    leaving: str
    released: str
    stuck: str
    still: str
    gone: str
    here: str  # 0790


@dataclass(frozen=True, slots=True)
class DrivesAway:  # pylint: disable=too-many-instance-attributes  # one per value
    """The values and the messages of `mh_drives.ps1.j2`."""

    texts: EjectTexts
    pages: tuple[tuple[str, str], ...]  # `library` → `/library/`: words and path
    file: str = EJECT_FILE
    path: str = EJECT_PATH
    run_header: str = RUN_HEADER
    states: type[EjectState] = EjectState
    answer_ms: int = 2000
    nas_every: int = NAS_EVERY_S
    asked_wait: int = ASKED_WAIT_S
    gone_wait: int = GONE_WAIT_S
    said_ms: int = 1200  # the page asks where its step is each second
    tries: int = 6  # half a second apart: a file closed late in the VM


def drives_away(page_commands: tuple[str, ...]) -> DrivesAway:
    """Gather them.

    Args:
        page_commands: The commands that open a page.

    Returns:
        The values, the messages translated.
    """
    pages = tuple(
        (" ".join(words), path)
        for words, path in SERVED_HERE.items()
        if words[0] in page_commands or "--pick" in words
    )
    return DrivesAway(_texts(), pages)


def _texts() -> EjectTexts:
    """Translate the messages.

    Returns:
        Them.
    """
    return EjectTexts(
        usage=shell_safe(_("mh eject <drive>: releases a USB stick, for example E:")),
        absent=say(_("{drive}: is not plugged in: nothing to release."), "drive"),
        fixed=say(
            _("{drive}: is a fixed disk, not a USB stick: mh does not release it."),
            "drive",
        ),
        tools=say(
            _(
                "{drive}: holds folders of Media Hygiene itself: close its page and "
                "its windows, then eject the drive in Windows."
            ),
            "drive",
        ),
        used=say(
            _(
                "{drive}: is used by an mh command in another window: wait for its "
                "end, then try again."
            ),
            "drive",
        ),
        busy=say(
            _(
                "The home page is working on your photos (a step, an audit): wait for "
                "its end, or stop it, before removing {drive}:"
            ),
            "drive",
        ),
        leaving=say(_("The home page starts again without {drive}:"), "drive"),
        released=say(
            _(
                "{drive}: is released. Now eject it in Windows (the USB icon near the "
                "clock, or a right-click on it in the Explorer), and wait for mh to "
                "say that you can remove it."
            ),
            "drive",
        ),
        stuck=say(
            _(
                "Docker Desktop still holds {drive}: quit Docker Desktop, then eject "
                "the drive in Windows. Do not pull it out before."
            ),
            "drive",
        ),
        still=say(
            _(
                "{drive}: is still there: remove it only once Windows says that it is "
                "safe."
            ),
            "drive",
        ),
        gone=say(_("Windows let go of {drive}: you can remove it."), "drive"),
        here=shell_safe(
            _("Your home page is already open: this page opens there, in your browser.")
        ),
    )

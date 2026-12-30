r"""What `mh pull` needs: its options for robocopy and its messages (0436).

`mh pull [--from <folder>] [--folder <folder>]… [--undo <run>]` is a host command of
`mh.ps1` (`mh_pull.ps1.j2`), the way back of `mh push`: the container decides and proves
(`pull-step`), reading the backup and the photos read-only; Windows copies with
`robocopy` into a waiting folder (`.mh-pull`, beside the photos), then renames each copy
proven to its place. The backup is never written, no file of the PC is ever replaced.
The bash `mh` refuses it, with the command to type in Windows PowerShell.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Final

from media_hygiene.i18n import _
from media_hygiene.scan.skipped_dirs import PULL_STAGE
from media_hygiene.services.launcher_menu import shell_safe
from media_hygiene.services.launcher_phone_say import say
from media_hygiene.services.launcher_push import copy_failed
from media_hygiene.services.next_command import LAUNCHER_FUNCTION
from media_hygiene.services.pull_lines import PULL_STEP, PullOrder, PullStep

# What the bash `mh` gives to paste in Windows PowerShell; never translated.
EXAMPLE: Final = rf"{LAUNCHER_FUNCTION} pull --from \\<NAS>\backup_photos"
# Data, attributes and times kept: the index knows a file by its path, size and date.
# `/XC /XN /XO`: a file already there is never replaced, whatever its size or date.
ROBOCOPY_BACK: Final = (
    *("/COPY:DAT", "/XC", "/XN", "/XO", "/R:1", "/W:1"),
    *("/FFT", "/NP", "/NFL", "/NDL", "/NJH", "/NJS"),
)
# Windows refuses a command line over 32,767 characters: the names of one robocopy.
NAMES_LENGTH: Final = 8000


@dataclass(frozen=True, slots=True)
class PullTexts:  # pylint: disable=too-many-instance-attributes  # one per message
    """The messages of `mh pull`, ready to sit inside double quotes."""

    usage: str
    no_source: str
    unreachable: str  # holds `${to}`
    no_drive: str  # holds `${letter}`
    no_plan: str
    ask: str
    declined: str
    copying: str  # holds `${made}`, `${total}`
    checking: str
    failed: str  # holds `${from}`, `${code}`
    not_placed: str  # holds `${file}`, `${why}`
    not_known: str  # holds `${place}`
    left: str  # holds `${temp}`
    windows: str  # the bash `mh`: why Windows only


@dataclass(frozen=True, slots=True)
class PullCommand:  # pylint: disable=too-many-instance-attributes  # one per value
    """What the scripts need to run, or refuse, `mh pull`."""

    texts: PullTexts
    step: str = PULL_STEP
    stage: str = PULL_STAGE
    example: str = EXAMPLE
    robocopy: tuple[str, ...] = ROBOCOPY_BACK
    names_length: int = NAMES_LENGTH
    steps: type[PullStep] = PullStep
    orders: type[PullOrder] = PullOrder


def pull_command() -> PullCommand:
    """Gather the values and the translated messages of `mh pull`.

    Returns:
        Them, the messages safe inside double quotes.
    """
    return PullCommand(
        PullTexts(
            usage=say(
                _(
                    "mh pull puts back what your photo folders lack from the folder of "
                    "mh push; --from <that folder> when mh does not know it; --folder "
                    "<a photo folder> for that one only; --undo <run> removes the "
                    "copies of a run; --try copies 20 photos to a temporary folder, "
                    "compares them, removes them."
                )
            ),
            no_source=say(
                _(
                    "The folder of mh push is not known on this PC (lost with the "
                    "disk?): type mh pull --from <the NAS folder>."
                )
            ),
            unreachable=say(
                _(
                    "Windows cannot open {to}: is the NAS on, the name right? "
                    "Nothing was changed."
                ),
                "to",
            ),
            no_drive=say(
                _(
                    "This PC has no drive {letter}: any more. Say where its "
                    "folders go, on another drive:"
                ),
                "letter",
            ),
            no_plan=say(
                _("The comparison with the backup failed: nothing was changed.")
            ),
            ask=say(_("Copy them back? (y/n)")),
            declined=say(_("Nothing was changed.")),
            copying=say(_("Copying: {made} of {total} files…"), "made", "total"),
            checking=say(
                _(
                    "Checking each copy against the backup (its SHA-256): it may "
                    "be long…"
                )
            ),
            failed=copy_failed(),
            not_placed=say(_("{file} could not take its place: {why}"), "file", "why"),
            not_known=say(
                _("{place} is not one of the photo folders of mh yet. Add it:"), "place"
            ),
            left=say(
                _("The temporary folder {temp} is still there: remove it."),
                "temp",
            ),
            windows=shell_safe(
                _(
                    "mh pull is for Windows only: Windows copies back what it copied "
                    "with mh push. Nothing was started."
                )
            ),
        )
    )

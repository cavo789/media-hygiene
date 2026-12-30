"""A USB stick being removed (0788): what `mh` says of it to the home page.

`mh eject E:`, typed or chosen on the page, makes `mh` stop the home server, release the
drive from Docker Desktop, then start the server again without it. `mh` writes where it
stands in `EJECT_FILE`, in the reports folder: `released` (Windows can eject it),
`stuck` (Docker Desktop still holds it), `gone` (Windows shows it no more: only then
may it be pulled out). The file goes once the drive is plugged in again.
"""

from __future__ import annotations

from enum import StrEnum
from typing import TYPE_CHECKING, Final

from pydantic import BaseModel, ConfigDict, ValidationError

from media_hygiene.services.folders_handed import read_handed
from media_hygiene.services.step_channel import said_in

if TYPE_CHECKING:
    from pathlib import Path

EJECT_FILE: Final = ".mh-eject.json"
EJECT: Final = "eject"  # the verb, and its step of the catalog


class EjectState(StrEnum):
    """Where the drive stands."""

    RELEASED = "released"
    STUCK = "stuck"
    GONE = "gone"


class Ejecting(BaseModel):
    """The content of the file."""

    model_config = ConfigDict(frozen=True, extra="ignore")

    drive: str
    state: EjectState


def ejecting(reports: Path) -> Ejecting | None:
    """Read what `mh` says of the drive being removed.

    Args:
        reports: The reports folder.

    Returns:
        It; None when no drive is, or when the file cannot be read.
    """
    said = said_in(reports / EJECT_FILE)
    try:
        return None if said is None else Ejecting.model_validate(said)
    except ValidationError:
        return None


def removable_drives(cache: Path) -> tuple[str, ...]:
    """The removable drives the home server uses, as `mh` handed them.

    Args:
        cache: The cache mount point.

    Returns:
        Their letters; none without a list.
    """
    try:
        handed = read_handed(cache)
    except OSError, ValueError:
        return ()
    return () if handed is None else handed.removable

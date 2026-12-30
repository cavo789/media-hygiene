r"""The list of folders `mh` hands to the home page, a JSON file in `/cache` (0813).

The container sees only the folders mounted: neither a disk not plugged in (left out of
the home server's mounts, 0359) nor whether a NAS answers. `mh` knows both, so at each
start of the home page (and after `mh folders add` or `remove`) it writes
`from-mh/folders.json` in the tool's folder of the user's home, mounted read-only on
`/cache/from-mh`: the photo folders, the backups and the quarantines, host paths and
states only, never what they hold. A folder is mounted, not the file: the file is
replaced whole while the server runs, and an older `mh` or a `docker run` typed by hand
simply leaves it out. The file is outside the reports folder, which a phone may read.
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import StrEnum
from typing import TYPE_CHECKING, Final, Literal

from pydantic import AwareDatetime, BaseModel, ConfigDict

from media_hygiene.text_files import read_user_text

if TYPE_CHECKING:
    from pathlib import Path

    from media_hygiene.paths.docker_run import Shell

HANDED_FOLDER: Final = "from-mh"  # in the user's home, and below `/cache`
HANDED_NAME: Final = "folders.json"
HANDED_VERSION: Final = 1


class FolderState(StrEnum):
    """What `mh` saw of a folder, as it writes it."""

    FOUND = "found"
    ABSENT = "absent"  # its disk is not plugged in, or it was renamed
    UNBORN = "unborn"  # a quarantine the first clean creates
    ANSWERS = "answers"  # a NAS
    SILENT = "silent"  # a NAS powered off, or refusing the password kept


class HandedFolder(BaseModel):
    """A folder of `mh`: its host path and its state."""

    model_config = ConfigDict(frozen=True, extra="ignore")

    path: str
    state: FolderState


class HandedFolders(BaseModel):
    """The content of the file."""

    model_config = ConfigDict(frozen=True, extra="ignore")

    version: Literal[1]  # `HANDED_VERSION`
    checked: AwareDatetime
    photos: tuple[HandedFolder, ...]
    backups: tuple[HandedFolder, ...]
    quarantines: tuple[HandedFolder, ...]
    removable: tuple[str, ...] = ()  # the letters of the USB sticks shared (0788)


@dataclass(frozen=True, slots=True)
class HandOver:
    """What the script needs to write the file and to mount its folder."""

    host: str  # its folder, `$HOME` for the shell to expand
    point: str  # the same one in the container
    name: str = HANDED_NAME
    version: int = HANDED_VERSION
    states: type[FolderState] = FolderState


def hand_over(shell: Shell, cache: Path) -> HandOver:
    """Where a script writes the file, and where the container reads it.

    Args:
        shell: The shell of the script.
        cache: The cache mount point.

    Returns:
        Both folders.
    """
    return HandOver(
        host=shell.home_folder(HANDED_FOLDER),
        point=(cache / HANDED_FOLDER).as_posix(),
    )


def read_handed(cache: Path) -> HandedFolders | None:
    """Read the list `mh` handed.

    Args:
        cache: The cache mount point.

    Returns:
        It; None when `mh` handed none (an older `mh`, or no `mh` at all).

    Raises:
        OSError: The file cannot be read.
        ValueError: It is not such a list: cut, another version, not text.
    """
    try:
        text = read_user_text(cache / HANDED_FOLDER / HANDED_NAME)
    except FileNotFoundError:
        return None
    return HandedFolders.model_validate_json(text)

"""What the `mh` launcher is written from: its commands, its folders, its options."""

from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING

from media_hygiene.paths.docker_run import Shell, Volume
from media_hygiene.services.launcher_menu import BROWSE_WAIT

if TYPE_CHECKING:
    from pathlib import Path

    from media_hygiene.services.launcher_nas import NasShare


@dataclass(frozen=True, slots=True)
class LauncherCommands:  # pylint: disable=too-many-instance-attributes  # one per role
    """Which commands exist, which change the photos, which serve a page."""

    names: tuple[str, ...]
    writers: tuple[str, ...]  # photos mounted read-write: no `:ro`
    pages: tuple[str, ...]  # `-p 127.0.0.1:<port>:<port>`
    data: tuple[str, ...]  # their output is read or redirected: no terminal, no input
    port: int
    offline: tuple[str, ...] = ()  # no network, unless they serve their page (0686)
    online_options: tuple[str, ...] = ()  # they give the network back: `--people`
    offline_options: tuple[str, ...] = ()  # they need none: `--no-describe`
    long: tuple[str, ...] = ()  # the computer kept awake, the end told (0179, 0185)
    backups: tuple[str, ...] = ()  # they take `--backup`: given each backup (0205)
    lan: bool = False  # `mh` alone opens the home page to the home network (0367)
    browse_wait: int = BROWSE_WAIT  # seconds `mh` waits for a page before giving up


@dataclass(frozen=True, slots=True)
class LauncherScript:  # pylint: disable=too-many-instance-attributes
    """Everything the script holds, rendered by the template of its shell."""

    shell: Shell
    data: tuple[Volume, ...]
    tools: tuple[Volume, ...]
    created: tuple[str, ...]  # the host folders `mh` creates
    environment: tuple[str, ...]
    commands: LauncherCommands
    data_dir: Path  # where `--photos` folders are mounted (`/data`)
    drives: tuple[Volume, ...] = ()  # `/quarantine/e`: each drive's own (0183)
    backups: tuple[Volume, ...] = ()  # compared, never changed: always `:ro` (0205)
    nas: tuple[NasShare, ...] = ()  # backups on a NAS: a Docker volume each (0245)

    @property
    def folders(self) -> str:
        """The folders to create, as the shell takes them in one command.

        Returns:
            `"a", "b"` for PowerShell, `"a" "b"` for bash; empty without folders.
        """
        separator = ", " if self.shell is Shell.POWERSHELL else " "
        return separator.join(f'"{folder}"' for folder in self.created)

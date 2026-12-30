r"""Which folders of `mh` cannot be read now: a disk not plugged in, a NAS silent.

The index still lists their files (0789): a page shows their kept previews and says why
nothing more opens, instead of a broken tile. The home server starts without such a
folder (0359), so it is not mounted: the list `mh` handed (`folders_handed`) names it.
A NAS that falls asleep later stays mounted: `NasGate` tells it, in a bounded time.
Without a list (a `docker run` typed by hand), only the NAS mounted are watched.
"""

from __future__ import annotations

import time
from dataclasses import dataclass, field
from enum import StrEnum
from typing import TYPE_CHECKING, Final

from media_hygiene.i18n import _
from media_hygiene.paths.host_paths import is_within
from media_hygiene.paths.nas_gate import NasGate
from media_hygiene.paths.unc import UNC_FOLDER
from media_hygiene.services.folders_handed import FolderState, read_handed

if TYPE_CHECKING:
    from collections.abc import Callable
    from pathlib import Path

    from media_hygiene.services.runtime import Runtime

_SHARE_PARTS: Final = 2  # `<host>/<share>` below `/data/unc`
_READ_S: Final = 5.0  # the list is asked for each tile, and read again after that
_MISSING: Final = frozenset({FolderState.ABSENT, FolderState.SILENT})


class AwayKind(StrEnum):
    """Why a folder cannot be read."""

    DISK = "disk"
    NAS = "nas"


def away_note(kind: AwayKind) -> str:
    """The two or three words of a tile, and of the list of folders.

    Args:
        kind: Why the folder cannot be read.

    Returns:
        Them, translated.
    """
    return _("NAS not reachable") if kind is AwayKind.NAS else _("Not plugged in")


@dataclass(frozen=True, slots=True)
class AwayFolder:
    r"""A folder of `mh` that cannot be read now."""

    host: str  # `E:\Photos`, as the user knows it
    point: Path  # where the container sees it, once it is there
    kind: AwayKind
    backup: bool = False


@dataclass(frozen=True, slots=True)
class Whereabouts:
    """Tells why a file cannot be read: kept as long as its server."""

    runtime: Runtime
    gate: NasGate = field(default_factory=NasGate)
    clock: Callable[[], float] = time.monotonic
    _read: list[tuple[float, tuple[AwayFolder, ...]]] = field(
        default_factory=list, compare=False
    )

    def share_of(self, path: Path) -> Path | None:
        """The NAS share a file lies on, when that share is mounted.

        Args:
            path: The file, in the container.

        Returns:
            The share's mount point, or None.
        """
        shares = self.runtime.locations.data_dir / UNC_FOLDER
        if not path.is_relative_to(shares):
            return None
        parts = path.relative_to(shares).parts[:_SHARE_PARTS]
        share = shares.joinpath(*parts)
        return share if share in self.runtime.mounts.mount_points else None

    def away(self, path: Path) -> AwayFolder | None:
        """The folder of a file, when that folder cannot be read now.

        Args:
            path: The file, in the container.

        Returns:
            It; None for a file whose folder is there. A NAS is waited for
            `PROBE_S` at most.
        """
        share = self.share_of(path)
        if share is not None:
            return None if self.gate.answers(share) else self._silent(share)
        return next(
            (folder for folder in self._handed() if is_within(path, folder.point)),
            None,
        )

    def folders(self) -> tuple[AwayFolder, ...]:
        """Every folder of `mh` that is not mounted, for the list of folders.

        Returns:
            Them; a NAS mounted but silent is told by `away`.
        """
        return self._handed()

    def seems_away(self, root: Path) -> bool | None:
        """What is known of a mounted folder of a NAS, without asking the NAS.

        Args:
            root: The folder, in the container.

        Returns:
            True when its last answer was a silence; None for any other folder.
        """
        share = self.share_of(root)
        return None if share is None else not self.gate.heard(share)

    def _silent(self, share: Path) -> AwayFolder:
        """A mounted share that does not answer.

        Args:
            share: Its mount point.

        Returns:
            The folder.
        """
        host = self.runtime.mapper.to_host(share)
        return AwayFolder(host, share, AwayKind.NAS, backup=True)

    def _handed(self) -> tuple[AwayFolder, ...]:
        """The folders `mh` found missing, read again after `_READ_S`.

        Returns:
            Them.
        """
        now = self.clock()
        if not self._read or now - self._read[0][0] >= _READ_S:
            self._read[:] = [(now, self._missing())]
        return self._read[0][1]

    def _missing(self) -> tuple[AwayFolder, ...]:
        """The folders `mh` found missing when it started this server.

        Returns:
            Them; none without a list, or with one that cannot be read.
        """
        try:
            handed = read_handed(self.runtime.locations.cache_dir)
        except OSError, ValueError:
            return ()
        if handed is None:
            return ()
        mounted = self.runtime.mounts.mount_points
        found = []
        for backup, folders in ((False, handed.photos), (True, handed.backups)):
            for folder in folders:
                point = self.runtime.mapper.to_container(folder.path)
                if folder.state not in _MISSING or point in mounted:
                    continue
                nas = folder.state is FolderState.SILENT
                kind = AwayKind.NAS if nas else AwayKind.DISK
                found.append(AwayFolder(folder.path, point, kind, backup))
        return tuple(found)

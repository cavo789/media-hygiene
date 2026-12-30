r"""Which folders `mh pull` restores, and where each goes on the PC (0436).

`mh push` keeps `C:\Photos` in `<target>\C\Photos`: each folder of the target goes back
to its own place. After a crash `mh` may know no photo folder, so the list comes from
the target alone: below each drive letter, each folder, followed down while it holds
nothing but one folder (`C/Users/me/Pictures`). `--folder C:\Photos` restores that one
only, and `--folder D/Photos=E:\Photos` restores it elsewhere: a disk that came back
under another letter, or another disk.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path
from typing import TYPE_CHECKING, Final

from media_hygiene.errors import MountError
from media_hygiene.i18n import _
from media_hygiene.paths.host_paths import is_within
from media_hygiene.services.pull_tree import found_folder, held_folders
from media_hygiene.services.push_place import host_parts, windows_host

if TYPE_CHECKING:
    from collections.abc import Sequence

    from media_hygiene.services.push_place import Target
    from media_hygiene.services.runtime import Runtime

# `D/Photos=E:\Photos`: a place on a drive; a folder's own name may hold `=`.
_MAPPED: Final = re.compile(r"^(.*?)=([A-Za-z]:(?:[\\/].*)?)$")


@dataclass(frozen=True, slots=True)
class PullFolder:
    """A folder of the target and its place on the PC."""

    prefix: str  # `C/Photos`, relative to the target
    host: str  # `C:\Photos`
    point: Path  # `/data/c/Photos`

    @property
    def argument(self) -> str:
        r"""The folder as `--folder` takes it.

        Returns:
            `C/Photos=C:\Photos`.
        """
        return f"{self.prefix}={self.host}"


def pull_folders(
    runtime: Runtime, target: Target, asked: Sequence[str]
) -> tuple[PullFolder, ...]:
    """List the folders to restore, each with its place on the PC.

    Args:
        runtime: Settings, mount points and output.
        target: The target of `mh push`.
        asked: The `--folder` values; none: every folder of the target.

    Returns:
        Them, by their path in the target.

    Raises:
        MountError: The target holds no such folder, two places overlap, or one
            overlaps the target.
    """
    folders = [_asked(runtime, target, text) for text in asked] or [
        _placed(runtime, prefix, _own_place(prefix))
        for prefix in held_folders(target.point)
    ]
    if not folders:
        raise MountError(
            _("{target} holds no photo folder of mh push: nothing to restore.").format(
                target=target.host
            )
        )
    for at, folder in enumerate(folders):
        others = [(one.point, Path(one.prefix)) for one in folders[:at]]
        for point, prefix in ((target.point, None), *others):
            if _overlap(folder.point, point) or (
                prefix is not None and _overlap(Path(folder.prefix), prefix)
            ):
                raise MountError(
                    _(
                        "{folder} overlaps another folder of this restore, or the "
                        "backup itself: nothing was changed."
                    ).format(folder=folder.host)
                )
    return tuple(sorted(folders, key=lambda folder: folder.prefix))


def _overlap(one: Path, other: Path) -> bool:
    """Tell whether two folders are the same, or one inside the other.

    Args:
        one: A folder.
        other: Another.

    Returns:
        True when they overlap.
    """
    return is_within(one, other) or is_within(other, one)


def _asked(runtime: Runtime, target: Target, text: str) -> PullFolder:
    """Read one `--folder`.

    Args:
        runtime: Settings, mount points and output.
        target: The target.
        text: What was typed.

    Returns:
        The folder, written as the target writes it.

    Raises:
        MountError: The target does not hold it.
    """
    mapped = _MAPPED.match(text)
    name, place = mapped.groups() if mapped else (text, "")
    parts = host_parts(name) if windows_host(name) else _split(name)
    prefix = found_folder(target.point, parts)
    if prefix is None:
        raise MountError(
            _("{target} holds no folder {folder}: nothing was changed.").format(
                target=target.host, folder=name
            )
        )
    drive, _colon, rest = place.replace("/", "\\").partition(":")
    own = f"{drive.upper()}:\\{rest.strip('\\')}" if place else _own_place(prefix)
    return _placed(runtime, prefix, own)


def _placed(runtime: Runtime, prefix: str, host: str) -> PullFolder:
    """Name the place of a folder in the container too.

    Args:
        runtime: Settings, mount points and output.
        prefix: The folder in the target.
        host: Its place on the PC.

    Returns:
        The folder.
    """
    return PullFolder(prefix, host, runtime.mapper.to_container(host))


def _own_place(prefix: str) -> str:
    r"""Where a folder of the target was on the PC.

    Args:
        prefix: `C/Photos/2019`.

    Returns:
        `C:\Photos\2019`.
    """
    drive, *rest = prefix.split("/")
    return f"{drive}:\\" + "\\".join(rest)


def _split(name: str) -> tuple[str, ...]:
    """The folders of a path relative to the target.

    Args:
        name: `D/Photos`, or with backslashes.

    Returns:
        `("D", "Photos")`.
    """
    return tuple(part for part in name.replace("\\", "/").split("/") if part)

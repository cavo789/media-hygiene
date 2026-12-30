"""`undo` of a run of `mh pull` (0436): the folders it filled must be mounted.

A folder restored after a crash may not be one of `mh`'s photo folders yet: its copies
would read as gone, and the undo would say so instead of removing them.
"""

from __future__ import annotations

from pathlib import Path
from typing import TYPE_CHECKING

from media_hygiene.errors import MountError
from media_hygiene.i18n import _

if TYPE_CHECKING:
    from collections.abc import Sequence

    from media_hygiene.actions.journal import JournalEntry
    from media_hygiene.services.runtime import Runtime


def ensure_places_mounted(runtime: Runtime, entries: Sequence[JournalEntry]) -> None:
    """Refuse to undo a pull whose copies lie in a folder that is not mounted.

    Args:
        runtime: Settings, mount points and output.
        entries: The run's entries.

    Raises:
        MountError: A copy of the run is outside every folder mounted.
    """
    roots = runtime.mounts.data_roots(runtime.locations.data_dir)
    for entry in entries:
        path = Path(entry.path)
        if not any(path.is_relative_to(root) for root in roots):
            raise MountError(
                _(
                    "{path} is in a folder that is not one of your photo folders: "
                    "nothing was changed."
                ).format(path=entry.host_path),
                _("Add its folder with mh folders add, then type the undo again."),
            )

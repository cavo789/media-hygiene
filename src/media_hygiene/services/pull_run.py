"""`mh pull`'s plan, in the container: the target of `mh push` against the PC (0436).

Read-only: the target and the photo folders are listed, a few files read to recognise a
move. Windows applies the plan (`mh_pull.ps1.j2`); `pull_journal` proves and journals
it.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING

from media_hygiene.actions.runs import new_run_id
from media_hygiene.services.pull_place import pull_folders
from media_hygiene.services.pull_plan import copied_size, plan_pull
from media_hygiene.services.pull_sides import list_pull
from media_hygiene.services.push_sources import push_target

if TYPE_CHECKING:
    from collections.abc import Mapping, Sequence

    from media_hygiene.plan.push_entries import Stat
    from media_hygiene.services.pull_place import PullFolder
    from media_hygiene.services.pull_plan import PullPlan
    from media_hygiene.services.push_place import Target
    from media_hygiene.services.runtime import Runtime


@dataclass(frozen=True, slots=True)
class PreparedPull:  # pylint: disable=too-many-instance-attributes  # one per plan line
    """The plan of a run, and what Windows needs to apply it."""

    target: Target
    run_id: str
    folders: tuple[PullFolder, ...]
    plan: PullPlan
    files: Mapping[str, Stat]  # the target's, by path relative to it
    threads: int = 1
    unread_target: int = 0
    unread_pc: int = 0

    @property
    def size(self) -> int:
        """The bytes to copy back.

        Returns:
            Them.
        """
        return copied_size(self.plan, self.files)

    @property
    def there(self) -> int:
        """How many files of the folders restored are already at their place.

        Returns:
            Them, the same size and date.
        """
        plan = self.plan
        lists = (plan.copies, plan.kept, plan.moved, plan.removed)
        return len(self.files) - sum(map(len, lists))


def prepare_pull(
    runtime: Runtime, target_host: str, asked: Sequence[str]
) -> PreparedPull:
    """Compare the target with the PC.

    Args:
        runtime: Settings, mount points and output.
        target_host: The target, as Windows writes it.
        asked: The `--folder` values; none: every folder of the target.

    Returns:
        The plan.
    """
    target = push_target(runtime, target_host)
    folders = pull_folders(runtime, target, asked)
    listing = list_pull(runtime, target, folders)
    return PreparedPull(
        target=target,
        run_id=new_run_id(runtime.locations.journal_dir),
        folders=folders,
        plan=plan_pull(listing.sides),
        files=listing.sides.target,
        threads=runtime.settings.push.threads,
        unread_target=listing.unread_target,
        unread_pc=listing.unread_pc,
    )

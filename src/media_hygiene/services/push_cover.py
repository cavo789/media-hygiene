"""Keep, or take out of use, the listing of the push target (0698).

`nas_cover` says what the listing is trusted for and everything that ends that trust;
here is where `mh push` writes it: once the target was listed again after the copies, or
by a plan that finds nothing to do, which proves the target just as well.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from typing import TYPE_CHECKING

from media_hygiene.console.formatting import human_number
from media_hygiene.errors import MountError
from media_hygiene.i18n import _, ngettext
from media_hygiene.paths.mount_kind import MountKind
from media_hygiene.services.nas_cover import Held, NasCover
from media_hygiene.services.nas_cover_file import (
    forget_cover,
    former_cover,
    keep_cover,
    read_cover,
)
from media_hygiene.services.nas_ends import read_ends
from media_hygiene.services.push_broken import ContentCheck

if TYPE_CHECKING:
    from media_hygiene.services.push_place import Target
    from media_hygiene.services.push_run import Prepared, Sides
    from media_hygiene.services.runtime import Runtime


@dataclass(frozen=True, slots=True)
class Found:
    """What a run found in the target: its files, those it just copied."""

    run_id: str
    target: Target
    sides: Sides
    copied: frozenset[str] = frozenset()  # paths in the target, read back first


def save_cover(runtime: Runtime, found: Found) -> None:
    """Read back the ends of the files not read yet, then keep the listing.

    Args:
        runtime: Settings, mount points and output.
        found: The target as this run listed it, nothing left to change there.
    """
    if not runtime.persistent(MountKind.CACHE):
        return
    cache_dir = runtime.locations.cache_dir
    known = _known(former_cover(cache_dir), found)
    todo = sorted(
        found.sides.target.keys() - known.keys(),
        key=lambda path: (path not in found.copied, path),
    )
    output = runtime.output
    if todo:
        output.info(
            ngettext(
                "Reading back the start and end of {count} file of the backup "
                "(a minute at most)…",
                "Reading back the start and end of {count} files of the backup "
                "(a minute at most)…",
                len(todo),
            ).format(count=human_number(len(todo)))
        )
    point = found.target.point
    read = read_ends([point / path for path in todo], runtime.settings.push.threads)
    known |= {path: read[point / path] for path in todo if point / path in read}
    check = ContentCheck(found.target, tuple(found.sides.sources))
    files = {
        str(check.pc_path(path)): Held(stat, known.get(path))
        for path, stat in found.sides.target.items()
    }
    now = datetime.now().astimezone()
    keep_cover(cache_dir, NasCover(found.run_id, found.target.host, now, files))
    if left := len(found.sides.target) - len(known):
        output.info(
            ngettext(
                "{count} file is left for the next mh push: until then, purge does "
                "not count its copy on the backup.",
                "{count} files are left for the next mh push: until then, purge does "
                "not count their copies on the backup.",
                left,
            ).format(count=human_number(left))
        )


def _known(former: NasCover, found: Found) -> dict[str, str]:
    """The digests of the former listing still good: same target, very same file.

    Args:
        former: The listing before this run.
        found: The target now.

    Returns:
        The digest by path in the target.
    """
    if former.target.casefold() != found.target.host.casefold():
        return {}
    check = ContentCheck(found.target, tuple(found.sides.sources))
    known: dict[str, str] = {}
    for path, stat in found.sides.target.items():
        held = former.files.get(str(check.pc_path(path)).casefold())
        fresh = path in found.copied
        if held is not None and held.ends and held.stat == stat and not fresh:
            known[path] = held.ends
    return known


def drop_cover(runtime: Runtime) -> None:
    """Take the listing out of use, before anything changes in the target.

    Args:
        runtime: Settings and mount points.

    Raises:
        MountError: It cannot be: the push must not start.
    """
    if not runtime.persistent(MountKind.CACHE):
        return
    try:
        forget_cover(runtime.locations.cache_dir)
    except OSError as exc:
        raise MountError(
            _("The cache cannot be written: nothing was changed on the backup.")
        ) from exc


def check_cover(runtime: Runtime, found: Found) -> None:
    """Take the listing out of use when the same target lost a file it names.

    Args:
        runtime: Settings and mount points.
        found: The target as a plan listed it.
    """
    cover = read_cover(runtime.locations.cache_dir)
    if cover.target.casefold() != found.target.host.casefold():
        return  # another folder: it says nothing of the one listed
    check = ContentCheck(found.target, tuple(found.sides.sources))
    there = {
        str(check.pc_path(path)).casefold(): stat
        for path, stat in found.sides.target.items()
    }
    roots = tuple(f"{source.point}/".casefold() for source in found.sides.sources)
    for path, held in cover.files.items():
        stat = there.get(path)
        if path.startswith(roots) and (stat is None or not stat.same(held.stat)):
            drop_cover(runtime)
            return


def note_plan(runtime: Runtime, prepared: Prepared) -> None:
    """What a plan alone says of the target: nothing to do, or a listing now wrong.

    Args:
        runtime: Settings, mount points and output.
        prepared: The plan.
    """
    if prepared.sides is None:
        return
    found = Found(prepared.run_id, prepared.target, prepared.sides)
    plan = prepared.plan
    todo = plan.moves or plan.copies or plan.removals or prepared.expired
    whole = prepared.sides.sources and not prepared.skipped
    if whole and not todo and not prepared.stopped:
        save_cover(runtime, found)
    else:
        check_cover(runtime, found)

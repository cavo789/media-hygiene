"""The files missing at their place whose content is elsewhere on the PC (0436).

`mh pull` does not copy them a second time. The index knows the same SHA-256 elsewhere
(a row of the file's own place, as the last audit wrote it), or a file of the same size
and date has the same first and last 64 KiB, as `mh push` recognises a move (after
`sort`, the index's row went with the file).
"""

from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass, field
from typing import TYPE_CHECKING, Final

from media_hygiene.index.repository import FactsRepository
from media_hygiene.plan.push_entries import Stat
from media_hygiene.scan.hashing import partial_digest

if TYPE_CHECKING:
    from collections.abc import Mapping
    from pathlib import Path

    from media_hygiene.services.runtime import Runtime

_DIGESTS: Final = (
    "SELECT path, size, mtime_ns, full_digest FROM files WHERE full_digest IS NOT NULL"
)


@dataclass(frozen=True, slots=True)
class KnownDigests:
    """What the index knows: a digest by path, for the file as it was then."""

    rows: Mapping[str, tuple[Stat, str]] = field(default_factory=dict)

    def digest(self, path: Path, stat: Stat) -> str | None:
        """The SHA-256 of a file, when the index read this very version.

        Args:
            path: Its container path.
            stat: Its size and time now.

        Returns:
            It, or None.
        """
        row = self.rows.get(str(path))
        return row[1] if row is not None and row[0].same(stat) else None


def known_digests(runtime: Runtime) -> KnownDigests:
    """Read the digests of the index.

    Args:
        runtime: Settings, mount points and output.

    Returns:
        Them; none without an index.
    """
    index = runtime.index_file
    if index is None or not index.is_file():
        return KnownDigests()
    with FactsRepository.open(index) as repository:
        rows = repository.connection.execute(_DIGESTS).fetchall()
    return KnownDigests(
        {row[0]: (Stat(int(row[1]), int(row[2])), row[3]) for row in rows}
    )


def find_moved(
    missing: Mapping[tuple[str, Path, Path], Stat],
    library: Mapping[Path, Stat],
    known: KnownDigests,
) -> tuple[dict[str, str], frozenset[str]]:
    """Find the missing files whose content is elsewhere on the PC.

    Args:
        missing: The files missing at their place: their path in the target, where the
            container reads them, their place on the PC.
        library: The PC's files.
        known: The digests of the index.

    Returns:
        A key by missing file, and the keys present on the PC: `plan_pull`'s digests.
    """
    if not missing or not library:
        return {}, frozenset()
    here = {known.digest(path, stat) for path, stat in library.items()} - {None}
    sizes: dict[int, list[Path]] = defaultdict(list)
    for path, stat in library.items():
        sizes[stat.size].append(path)
    digests: dict[str, str] = {}
    for (relative, source, place), stat in missing.items():
        digest = known.digest(place, stat)
        if digest is not None and digest in here:
            digests[relative] = digest
            continue
        twins = (
            [p for p in sizes[stat.size] if library[p].same(stat)] if stat.size else []
        )
        if any(_same(source, twin) for twin in twins):
            digests[relative] = relative
    return digests, frozenset(digests.values())


def _same(source: Path, twin: Path) -> bool:
    """Compare the first and last 64 KiB of two files.

    Args:
        source: The target's file.
        twin: A file of the PC.

    Returns:
        True when they match; False when one cannot be read.
    """
    try:
        return partial_digest(source) == partial_digest(twin)
    except OSError:
        return False

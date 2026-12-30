"""The slow facts of *Are my photos safe?* kept in `/cache` (0692).

What exists nowhere else in the quarantine (`only_copies`) and the drives to plug in
(`held_back`) read every journal of the runs still set aside and stat every file they
name: 0.2 s for 5,000 files in the devcontainer, far more through Docker Desktop's file
sharing. They are kept in `/cache/home-safety.json` with the key they were read under,
and read again only when the key changes (`safety_key` lists what they depend on).

A cache never written (no persistent `/cache`) or unreadable: read as before.
"""

from __future__ import annotations

import contextlib
import json
from dataclasses import dataclass
from typing import TYPE_CHECKING, Final

from media_hygiene.index.safety_counts import missing_there
from media_hygiene.paths.mount_kind import MountKind
from media_hygiene.services.nas_cover_file import read_cover
from media_hygiene.services.only_copies import only_copies
from media_hygiene.services.only_count import only_count
from media_hygiene.services.quarantines import held_back
from media_hygiene.services.safety_key import backup_points, index_of, safety_key

if TYPE_CHECKING:
    from pathlib import Path

    from media_hygiene.services.runtime import Runtime
    from media_hygiene.services.safety_key import SlowAsk

SAFETY_CACHE_NAME: Final = "home-safety.json"


@dataclass(frozen=True, slots=True)
class SlowFacts:
    """The two facts of the card that read the quarantine file by file."""

    only: int  # files of the quarantine that exist nowhere else
    unplugged: tuple[str, ...]  # drives whose quarantine is not mounted
    nas: int = 0  # files of the quarantine whose only other copy is on the NAS
    # photos of the index the last push did not find in its target (0698); None: unknown
    missing: int | None = None


def slow_facts(ask: SlowAsk) -> SlowFacts:
    """The slow facts, from the cache when nothing they depend on changed.

    Args:
        ask: The runtime, the runs, the quarantines.

    Returns:
        The facts.
    """
    runtime = ask.runtime
    key = safety_key(ask)
    cache = (
        runtime.locations.cache_dir / SAFETY_CACHE_NAME
        if runtime.persistent(MountKind.CACHE)
        else None
    )
    kept = _read(cache, key) if cache is not None else None
    if kept is not None:
        return kept
    journal_dir = runtime.locations.journal_dir
    # From the index: 55 s of stats through Docker Desktop became a query (2026-11-11).
    counted = only_count(index_of(runtime), journal_dir, ask.runs)
    if counted is None:  # no index: the disk is asked, file by file
        found = only_copies(ask.folders, runtime.locations, ask.runs)
        only, nas = len(found.files), found.nas
    else:
        only, nas = counted.only, counted.nas
    unplugged = tuple(sorted(set(held_back(runtime, ask.runs).values())))
    facts = SlowFacts(only, unplugged, nas, _missing(runtime))
    if cache is not None:
        _write(cache, key, facts)
    return facts


def _missing(runtime: Runtime) -> int | None:
    """Count the photos of the index that the last push did not find in its target.

    Args:
        runtime: Settings and mount points.

    Returns:
        Them, the backup folders left out; None without a listing or an index.
    """
    cover = read_cover(runtime.locations.cache_dir)
    if cover.made is None:
        return None
    return missing_there(
        index_of(runtime),
        {path: held.stat for path, held in cover.files.items()},
        backup_points(runtime),
    )


def _read(cache: Path, key: str) -> SlowFacts | None:
    """The facts kept under this key.

    Args:
        cache: `/cache/home-safety.json`.
        key: The key now.

    Returns:
        They, or None: no cache, another key, a file that does not load.
    """
    try:
        kept = json.loads(cache.read_text("utf-8"))
        if kept["key"] != key:
            return None
        unplugged = tuple(str(d) for d in kept["unplugged"])
        missing = None if kept["missing"] is None else int(kept["missing"])
        return SlowFacts(int(kept["only"]), unplugged, int(kept["nas"]), missing)
    except OSError, ValueError, KeyError, TypeError:
        return None


def _write(cache: Path, key: str, facts: SlowFacts) -> None:
    """Keep the facts under their key, atomically; a write refused is skipped.

    Args:
        cache: `/cache/home-safety.json`.
        key: Their key.
        facts: The facts.
    """
    said = {
        "key": key,
        "only": facts.only,
        "unplugged": list(facts.unplugged),
        "nas": facts.nas,
        "missing": facts.missing,
    }
    temporary = cache.with_name(f".{cache.name}.tmp")
    with contextlib.suppress(OSError):
        temporary.write_text(json.dumps(said), "utf-8")
        temporary.replace(cache)

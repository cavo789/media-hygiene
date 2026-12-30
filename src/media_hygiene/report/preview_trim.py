"""Keep the folder of previews (`preview_cache`) within its bound."""

from __future__ import annotations

import contextlib
from typing import TYPE_CHECKING, Final

if TYPE_CHECKING:
    from pathlib import Path

# Beyond the bound (`[cache] previews_max_gb`), the previews used least recently go,
# down to this share of it (so that the next report does not trim again).
_TRIMMED_SHARE: Final = 0.8


def trim_previews(folder: Path | None, budget: int) -> int:
    """Keep the cache folder within its bound, the previews used least recently first.

    Args:
        folder: The cache folder of previews, or None.
        budget: The bound, in bytes.

    Returns:
        How many previews were removed.
    """
    if folder is None:
        return 0
    try:
        kept = [
            (stat.st_mtime_ns, stat.st_size, path)
            for path in folder.iterdir()
            if path.is_file() and (stat := path.stat())
        ]
    except OSError:
        return 0
    total = sum(size for _used, size, _path in kept)
    if total <= budget:
        return 0
    removed = 0
    for _used, size, path in sorted(kept):
        if total <= budget * _TRIMMED_SHARE:
            break
        with contextlib.suppress(OSError):
            path.unlink()
            total -= size
            removed += 1
    return removed

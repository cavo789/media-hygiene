"""Read back the first and last 64 KiB of the files of the push target (0698).

128 KiB per file over the network: a whole library takes minutes the first time, so a
run stops after `ENDS_SECONDS` and the next push goes on where it stopped. The files
just copied come first; a file already read, its size and date unchanged to the
nanosecond, is not read again.
"""

from __future__ import annotations

import time
from concurrent.futures import ThreadPoolExecutor
from typing import TYPE_CHECKING, Final

from media_hygiene.scan.hashing import partial_digest

if TYPE_CHECKING:
    from collections.abc import Sequence
    from pathlib import Path

# How long a push may spend reading the target back, after its copies.
ENDS_SECONDS: Final = 60.0


def read_ends(
    files: Sequence[Path], threads: int, seconds: float = ENDS_SECONDS
) -> dict[Path, str]:
    """Digest the ends of files of the target, for a limited time.

    Args:
        files: Them, the first ones read first.
        threads: How many at once, `[push] threads`.
        seconds: No file is started after that long.

    Returns:
        The digest of each file read; one unreadable, or not reached, is left out.
    """
    end = time.monotonic() + seconds

    def one(file: Path) -> str | None:
        """Digest one file, unless the time is over.

        Args:
            file: The file.

        Returns:
            Its digest, or None.
        """
        if time.monotonic() >= end:
            return None
        try:
            return partial_digest(file)
        except OSError:
            return None

    with ThreadPoolExecutor(max_workers=max(1, threads)) as pool:
        digests = pool.map(one, files)
        return {
            file: digest
            for file, digest in zip(files, digests, strict=True)
            if digest is not None
        }

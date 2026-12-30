"""The options of every `docker run` of `mh`: the least privilege it works with (0686).

No Linux capability, no way to gain one, a cap on the processes, and no network for the
commands which need none (`cli/network.py`). A `mh.sh` typed by root (a WSL without a
user) keeps the two rights root writes with: the cache belongs to the image's user.
The root file system stays writable: `--read-only` would need `/tmp` in memory, where a
page prepares videos of several GB.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Final

from media_hygiene.paths.docker_run import LEAST_PRIVILEGE, ROOT_RIGHTS

# Threads count: a decoding process per core, each library with a thread per core.
PIDS_LIMIT: Final = 8192
_NO_NETWORK: Final = "--network none"


@dataclass(frozen=True, slots=True)
class PrivilegeOptions:
    """What the templates write in each `docker run`."""

    base: str = f"{LEAST_PRIVILEGE} --pids-limit {PIDS_LIMIT}"
    offline: str = _NO_NETWORK
    root: str = ROOT_RIGHTS

    @property
    def offline_words(self) -> tuple[str, ...]:
        """The same option, a word each, for an array of the shell.

        Returns:
            `--network`, `none`.
        """
        return tuple(self.offline.split())

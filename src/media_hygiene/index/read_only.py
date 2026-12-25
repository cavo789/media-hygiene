"""Open the index file read-only: no upgrade, no journal file, even on a `:ro` cache.

A writer killed in the middle of a transaction (Windows crash, power cut, Docker
Desktop stopped) leaves a *hot journal*, `index.sqlite-journal`: the pages to put back
before anyone reads. Putting them back is a write, so SQLite refuses it to a read-only
connection ("attempt to write a readonly database"). `connect_read_only` then opens
the file read-write once, which puts them back, and reads as usual (0561).

The journal of a live writer looks the same but for the locks it holds: SQLite calls a
journal hot only when nobody holds the write lock, and rolls it back under an
exclusive one. Two containers see each other's locks on a Windows folder (measured
2026-12-25 between two containers, on `C:` as WSL mounts it, 9p `drvfs`). On a disk
where they would not, rolling back a live transaction damages the index: a journal
written to a moment ago is therefore left alone, whatever the locks say.
"""

from __future__ import annotations

import logging
import sqlite3
import time
from contextlib import closing
from typing import TYPE_CHECKING, Final

from media_hygiene.i18n import _

if TYPE_CHECKING:
    from pathlib import Path

_LOGGER: Final = logging.getLogger(__name__)
_READ_ONLY: Final = "?mode=ro"
_READ_WRITE: Final = "?mode=rw"  # never creates the file
_JOURNAL: Final = "-journal"
_READ: Final = "PRAGMA schema_version"  # the cheapest read: the journal is seen first
_NO_WAIT: Final = 0.0
QUIET_SECONDS: Final = 10.0  # a journal written to since then may have a live writer


def connect_read_only(index_file: Path) -> sqlite3.Connection:
    """Open an index file without the right to change it.

    An index left by an interrupted writer is put back in order first, when the cache
    can be written; otherwise the first read says why it is refused.

    Args:
        index_file: The index.

    Returns:
        The connection, to close after use.

    Raises:
        sqlite3.Error: The file cannot be opened.
    """
    file = index_file.resolve()
    if _abandoned(file) and _rolled_back(file):
        _LOGGER.warning(
            _("mh was interrupted last time: the index was put back in order.")
        )
    # A page answers in a thread beside its event loop (2026-11-15); SQLite is built
    # serialized (`sqlite3.threadsafety == 3`): one connection may serve any thread.
    return sqlite3.connect(
        f"{file.as_uri()}{_READ_ONLY}", uri=True, check_same_thread=False
    )


def _abandoned(file: Path) -> bool:
    """Tell whether a dead writer left a journal to roll back.

    Args:
        file: The index.

    Returns:
        True when SQLite refuses to read because of it, and nobody wrote to it lately.
    """
    try:
        written = file.with_name(file.name + _JOURNAL).stat().st_mtime
    except OSError:  # the usual case: no journal, nothing more to ask
        return False
    if abs(time.time() - written) < QUIET_SECONDS:
        return False
    try:
        with closing(
            sqlite3.connect(f"{file.as_uri()}{_READ_ONLY}", timeout=_NO_WAIT, uri=True)
        ) as probe:
            probe.execute(_READ).fetchone()
    except sqlite3.Error as refused:  # any other error is for the caller's first read
        code = getattr(refused, "sqlite_errorcode", None)
        return code == sqlite3.SQLITE_READONLY_ROLLBACK
    return False


def _rolled_back(file: Path) -> bool:
    """Let SQLite roll the journal back, under its own locks.

    Args:
        file: The index.

    Returns:
        True once the index can be read; False when it cannot be written (`:ro`).
    """
    try:
        with closing(
            sqlite3.connect(f"{file.as_uri()}{_READ_WRITE}", uri=True)
        ) as writer:
            writer.execute(_READ).fetchone()
    except sqlite3.Error:
        return False
    return True

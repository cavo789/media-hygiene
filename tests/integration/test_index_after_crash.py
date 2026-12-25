"""0561: the pages read an index whose writer was killed in the middle of a write."""

from __future__ import annotations

import os
import signal
import sqlite3
import subprocess
import sys
from contextlib import closing, contextmanager
from pathlib import Path
from typing import TYPE_CHECKING, Final

import pytest

from media_hygiene.constants import MediaKind
from media_hygiene.errors import MountError
from media_hygiene.index.facts import FileFacts
from media_hygiene.index.read_only import QUIET_SECONDS, connect_read_only
from media_hygiene.index.repository import FactsRepository
from media_hygiene.scan.models import MediaFile
from media_hygiene.services.backup_archive import copy_index
from media_hygiene.services.search import open_search
from tests.support.runtime import make_locations, make_runtime

if TYPE_CHECKING:
    from collections.abc import Iterator

    from media_hygiene.services.runtime import Runtime

_KEPT: Final = 2000  # rows committed before the crash
_COUNT: Final = "SELECT COUNT(*), COUNT(full_digest) FROM files"
_INTACT: Final = "PRAGMA integrity_check"
_SAID: Final = "the index was put back in order"
# Changes every row and says so, then waits for a line: `commit`, or a kill. The first
# argument is the page cache: a tiny one sends half-written pages to the index itself.
_WRITER: Final = """
import sqlite3, sys
connection = sqlite3.connect(sys.argv[2])
connection.execute(f"PRAGMA cache_size = {sys.argv[1]}")
connection.execute("UPDATE files SET full_digest = NULL")
print("writing", flush=True)
sys.stdin.readline()
connection.commit()
connection.close()
"""
_TINY_CACHE: Final = 5
_BIG_CACHE: Final = 100_000


@contextmanager
def _writer(index: Path, cache: int) -> Iterator[subprocess.Popen[str]]:
    """Another process in the middle of a transaction, as an audit is."""
    with subprocess.Popen(  # noqa: S603 - the test's own interpreter and script
        [sys.executable, "-c", _WRITER, str(cache), str(index)],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        text=True,
    ) as process:
        assert process.stdout is not None
        assert process.stdout.readline() == "writing\n"
        yield process


def _journal(index: Path) -> Path:
    """The rollback journal SQLite keeps beside the index."""
    return index.with_name(f"{index.name}-journal")


def _age(index: Path) -> None:
    """The journal was last written to before the PC started again."""
    written = _journal(index).stat().st_mtime - 2 * QUIET_SECONDS
    os.utime(_journal(index), (written, written))


def _crash(index: Path) -> None:
    """Kill a writer whose half-written pages already reached the index."""
    with _writer(index, _TINY_CACHE) as process:
        process.kill()
    assert process.returncode == -signal.SIGKILL
    assert _journal(index).stat().st_size > 0


@pytest.fixture(name="runtime")
def _runtime(tmp_path: Path) -> Runtime:
    """A cache whose index holds committed rows."""
    locations = make_locations(tmp_path)
    locations.cache_dir.mkdir(parents=True, exist_ok=True)
    with FactsRepository.open(locations.index_file) as index:
        for number in range(_KEPT):
            path = Path(f"/data/c/{number}.jpg")
            file = MediaFile(path, 1, 1, MediaKind.IMAGE)
            index.put(file, FileFacts(full_digest="d" * 64))
    return make_runtime(locations)


@pytest.fixture(name="index")
def _index(runtime: Runtime) -> Path:
    """Its file."""
    return runtime.locations.index_file


@pytest.fixture(name="read_only_cache")
def _read_only_cache(index: Path) -> Iterator[Path]:
    """The index left by a crash, on a cache nobody can write (`:ro`)."""
    if os.geteuid() == 0:
        pytest.skip("root writes everywhere")
    _crash(index)
    _age(index)
    index.chmod(0o444)
    index.parent.chmod(0o555)
    yield index
    index.parent.chmod(0o755)


def _assert_as_committed(connection: sqlite3.Connection) -> None:
    """Every row as before the interrupted write, the file sound."""
    assert connection.execute(_COUNT).fetchone() == (_KEPT, _KEPT)
    assert connection.execute(_INTACT).fetchone() == ("ok",)


def test_a_plain_read_only_open_is_refused_after_a_crash(index: Path) -> None:
    """What the maintainer saw (2026-11-01), reproduced with SQLite alone."""
    _crash(index)
    uri = f"{index.as_uri()}?mode=ro"
    with (
        closing(sqlite3.connect(uri, uri=True)) as plain,
        pytest.raises(sqlite3.OperationalError, match="readonly database") as refused,
    ):
        plain.execute(_COUNT)
    assert refused.value.sqlite_errorcode == sqlite3.SQLITE_READONLY_ROLLBACK


def test_the_index_is_put_back_in_order_and_said_once(
    index: Path, caplog: pytest.LogCaptureFixture
) -> None:
    """The first reader rolls the interrupted write back; the next has nothing to do."""
    _crash(index)
    _age(index)
    with closing(connect_read_only(index)) as connection:
        _assert_as_committed(connection)
        with pytest.raises(sqlite3.OperationalError):  # still without the right to
            connection.execute("DELETE FROM files")
    assert not _journal(index).exists()
    connect_read_only(index).close()
    assert [_SAID in line for line in caplog.messages] == [True]


def test_the_library_opens_after_a_crash(runtime: Runtime, index: Path) -> None:
    """`open_search`, behind *Find*, *Browse* and *Events*: no `mh audit` first."""
    _crash(index)
    _age(index)
    with open_search(runtime, words=False) as search:
        _assert_as_committed(search.connection)


def test_a_backup_is_made_after_a_crash(index: Path, tmp_path: Path) -> None:
    """The readers that opened the file their own way go through the same door."""
    _crash(index)
    _age(index)
    copy_index(index, tmp_path / "copy.sqlite")
    with closing(sqlite3.connect(tmp_path / "copy.sqlite")) as copy:
        _assert_as_committed(copy)


def test_a_page_already_open_reads_again(index: Path) -> None:
    """The writer dies while the home page is open: any new reader repairs for all."""
    with closing(connect_read_only(index)) as opened:
        _assert_as_committed(opened)
        _crash(index)
        _age(index)
        with pytest.raises(sqlite3.OperationalError, match="readonly database"):
            opened.execute(_COUNT)
        connect_read_only(index).close()
        _assert_as_committed(opened)


@pytest.mark.parametrize("cache", [_TINY_CACHE, _BIG_CACHE])
def test_the_journal_of_a_live_writer_is_left_alone(
    index: Path, cache: int, caplog: pytest.LogCaptureFixture
) -> None:
    """An audit is writing, slowly: its journal stays, and its commit is whole."""
    with _writer(index, cache) as audit:
        _age(index)  # even with nothing written for a while: its locks speak for it
        before = _journal(index).read_bytes()
        connect_read_only(index).close()
        assert _journal(index).read_bytes() == before
        audit.communicate("commit\n")
    assert audit.returncode == 0
    assert not caplog.messages
    with closing(connect_read_only(index)) as connection:
        assert connection.execute(_COUNT).fetchone() == (_KEPT, 0)
        assert connection.execute(_INTACT).fetchone() == ("ok",)


def test_a_journal_just_written_to_is_left_alone(index: Path) -> None:
    """Should a disk hide the locks of another container: no rollback under a writer."""
    _crash(index)
    before = _journal(index).read_bytes()
    with (
        closing(connect_read_only(index)) as connection,
        pytest.raises(sqlite3.OperationalError, match="readonly database"),
    ):
        connection.execute(_COUNT)
    assert _journal(index).read_bytes() == before


def test_a_read_only_cache_keeps_the_refusal(
    runtime: Runtime, read_only_cache: Path, caplog: pytest.LogCaptureFixture
) -> None:
    """A `:ro` cache cannot be repaired: the reason and the audit are given."""
    with pytest.raises(MountError, match="readonly database") as refused:
        open_search(runtime, words=False)
    assert refused.value.command == "mh audit"
    assert _journal(read_only_cache).exists()
    assert not caplog.messages


def test_a_sound_index_says_nothing(
    index: Path, caplog: pytest.LogCaptureFixture
) -> None:
    """No crash, no word: the usual case."""
    with closing(connect_read_only(index)) as connection:
        _assert_as_committed(connection)
    assert not caplog.messages

"""`mh pull --try` (0776): photos drawn, copied apart by a stand-in, compared, noted."""

from __future__ import annotations

import os
import shutil
from typing import TYPE_CHECKING

import pytest
import typer

from media_hygiene.cli.pull_try import run_try
from media_hygiene.errors import MountError
from media_hygiene.services import restore_try
from media_hygiene.services.pull_lines import PullStep, read_pull
from media_hygiene.services.push_sources import push_target
from media_hygiene.services.restore_note import TRY_NOTE, last_try
from media_hygiene.services.restore_try import TRIED, TryJob, draw
from tests.integration.test_push_run import PHOTOS, TARGET, backed_up, mounted
from tests.support.demo import build_demo

if TYPE_CHECKING:
    from pathlib import Path

    from media_hygiene.paths.locations import Locations

INTO = "C:\\Temp\\mh-try-1\\.mh-pull"


@pytest.fixture
def job(locations: Locations) -> TryJob:
    """The demo's photos pushed, a temporary folder of Windows."""
    build_demo(locations.data_dir)
    runtime = mounted(locations)
    backed_up(runtime)
    return TryJob(runtime, push_target(runtime, TARGET), INTO)


def _tree(folder: Path) -> dict[str, tuple[bytes, int]]:
    """Every file of a folder: its bytes and date."""
    return {
        str(path): (path.read_bytes(), path.stat().st_mtime_ns)
        for path in folder.rglob("*")
        if path.is_file()
    }


def _copied(job: TryJob, lines: list[str]) -> list[Path]:
    """What `_mh_pull_copy` does: each file into the folder its line names."""
    made = []
    for line in lines:
        _copy, folder, into, name, *_rest = line.split("\t")
        waiting = job.runtime.mapper.to_container(into)
        waiting.mkdir(parents=True)
        source = job.runtime.mapper.to_container(folder) / name
        made.append(waiting / name)
        shutil.copy2(source, waiting / name)
    return made


def _compare(job: TryJob, monkeypatch: pytest.MonkeyPatch, lines: list[str]) -> None:
    """The closing step, the lines drawn on its stdin."""
    monkeypatch.setattr("media_hygiene.cli.pull_try.read_lines", lambda: lines)
    run_try(job, PullStep.TRIED)


def test_photos_come_back_and_nothing_else_is_written(
    job: TryJob, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Every photo good, the note read back; the photos and the backup untouched."""
    data = job.runtime.locations.data_dir
    before = _tree(data / PHOTOS), _tree(data / "e")
    lines = draw(job)
    names = [entry.path for entry in read_pull(lines).copies]
    assert 0 < len(names) <= TRIED
    assert len(set(names)) == len(names)
    _copied(job, lines)
    _compare(job, monkeypatch, lines)
    made = last_try(job.runtime.locations.cache_dir)
    assert made is not None
    assert made.passed
    assert (made.target, made.tried) == (TARGET, len(names))
    assert (_tree(data / PHOTOS), _tree(data / "e")) == before


@pytest.mark.parametrize("name", ["missing", "cut", "backup damaged"])
def test_a_photo_that_does_not_come_back_fails_the_try(
    job: TryJob, monkeypatch: pytest.MonkeyPatch, name: str
) -> None:
    """Never copied, other bytes, or the backup's file no longer the PC's photo."""
    lines = draw(job)
    copies = _copied(job, lines)
    if name == "missing":
        copies[0].unlink()
    elif name == "cut":
        copies[0].write_bytes(copies[0].read_bytes()[:-1])
    else:  # the same size and date, other bytes: only the PC's photo tells
        entry = read_pull(lines).copies[0]
        kept = job.target.point / entry.path
        stat = kept.stat()
        data = kept.read_bytes()
        for file in (kept, copies[0]):
            file.write_bytes(data[:-1] + bytes([data[-1] ^ 1]))
            restore_dates(file, stat.st_mtime_ns)
    with pytest.raises(typer.Exit):
        _compare(job, monkeypatch, lines)
    made = last_try(job.runtime.locations.cache_dir)
    assert made is not None
    assert not made.passed
    assert made.good == made.tried - 1


def restore_dates(file: Path, mtime_ns: int) -> None:
    """Give a file its date back, as a damage by the disk leaves it."""
    os.utime(file, ns=(mtime_ns, mtime_ns))


def test_a_photo_edited_or_gone_on_the_pc_still_comes_back(
    job: TryJob, monkeypatch: pytest.MonkeyPatch
) -> None:
    """After a crash the PC holds nothing: the backup alone is compared."""
    lines = draw(job)
    _copied(job, lines)
    photos = job.runtime.locations.data_dir / PHOTOS
    shutil.rmtree(photos)
    photos.mkdir()
    _compare(job, monkeypatch, lines)
    made = last_try(job.runtime.locations.cache_dir)
    assert made is not None
    assert made.passed


def test_no_more_than_twenty_photos(
    job: TryJob, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A sample, not the library."""
    monkeypatch.setattr(restore_try, "TRIED", 2)
    assert len(draw(job)) == 2


def test_an_empty_backup_or_no_folder_is_said(job: TryJob) -> None:
    """No photo to try, or no temporary folder: refused, nothing noted."""
    shutil.rmtree(job.target.point / "C")
    with pytest.raises(MountError, match="holds no photo"):
        run_try(job, PullStep.TRY)
    with pytest.raises(MountError, match="No temporary folder"):
        run_try(TryJob(job.runtime, job.target, ""), PullStep.TRY)
    assert not (job.runtime.locations.cache_dir / TRY_NOTE).exists()

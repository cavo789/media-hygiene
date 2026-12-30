"""When `mh push` trusts, and stops trusting, its listing of the NAS (0698).

The stand-in for Windows is `test_push_run`'s: the listing is the one a real run keeps.
"""

from __future__ import annotations

import os
import shutil
from typing import TYPE_CHECKING

import pytest

from media_hygiene.cli.cmd_push_flow import StepCall, run_step
from media_hygiene.errors import MountError
from media_hygiene.index.repository import FactsRepository
from media_hygiene.index.safety_counts import missing_there
from media_hygiene.scan.hashing import partial_digest
from media_hygiene.services import nas_ends, push_cover
from media_hygiene.services.nas_cover_file import cover_file, read_cover
from media_hygiene.services.push_cover import drop_cover
from media_hygiene.services.push_lines import PushStep, plan_lines
from media_hygiene.services.push_run import prepare_push
from media_hygiene.services.push_sources import push_target
from tests.integration.test_push_run import (
    PHOTOS,
    TARGET,
    backed_up,
    mounted,
    windows,
)
from tests.support.demo import build_demo

if TYPE_CHECKING:
    from pathlib import Path

    from media_hygiene.paths.locations import Locations
    from media_hygiene.services.nas_cover import NasCover
    from media_hygiene.services.runtime import Runtime

FIRST = "2019/Vacances/IMG_0001.jpg"
SECOND = "2019/Vacances/IMG_0002.jpg"


@pytest.fixture
def runtime(locations: Locations) -> Runtime:
    """The demo's photos pushed once, the listing kept."""
    build_demo(locations.data_dir)
    made = mounted(locations)
    backed_up(made)
    return made


def _cover(runtime: Runtime) -> NasCover:
    """The listing in use."""
    return read_cover(runtime.locations.cache_dir)


def _photo(runtime: Runtime, name: str = FIRST) -> Path:
    """A photo of the PC."""
    return runtime.locations.data_dir / PHOTOS / name


def _on_nas(runtime: Runtime, name: str = FIRST) -> Path:
    """Its copy."""
    return runtime.locations.data_dir / "e/Backup/C/Family Photos" / name


def _step(
    runtime: Runtime, monkeypatch: pytest.MonkeyPatch, step: PushStep, *lines: str
) -> None:
    """One step of the container, its lines on stdin."""
    monkeypatch.setattr("media_hygiene.cli.cmd_push_flow.read_lines", lambda: lines)
    run_step(runtime, step, StepCall(TARGET))


def test_a_proven_push_keeps_what_it_read_back(runtime: Runtime) -> None:
    """Every file, its size, date and ends as the target holds them; the date said."""
    cover = _cover(runtime)
    assert cover.target == TARGET
    assert cover.made is not None
    held = cover.files[str(_photo(runtime)).casefold()]
    assert held.ends == partial_digest(_on_nas(runtime))
    assert all(one.ends for one in cover.files.values())


def test_an_interrupted_push_claims_nothing(
    runtime: Runtime, monkeypatch: pytest.MonkeyPatch
) -> None:
    """From `start` on, before any rename; until a push is proven again."""
    _photo(runtime).unlink()
    _photo(runtime, SECOND).write_bytes(b"edited since")
    lines = list(plan_lines(prepare_push(runtime, TARGET, anyway=True)))
    assert _cover(runtime).made is not None  # planned only: the target is as listed
    _step(runtime, monkeypatch, PushStep.START, *lines)
    assert _cover(runtime).made is None
    backed_up(runtime)
    assert _cover(runtime).made is not None


def test_a_listing_that_cannot_be_dropped_stops_the_push(
    runtime: Runtime, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Going on would leave a listing wrong: refused, nothing changed."""

    def refuse(_cache_dir: Path) -> None:
        """A cache nobody can write."""
        raise PermissionError

    monkeypatch.setattr(push_cover, "forget_cover", refuse)
    with pytest.raises(MountError, match="nothing was changed"):
        drop_cover(runtime)


def test_undoing_a_push_drops_the_listing(
    runtime: Runtime, monkeypatch: pytest.MonkeyPatch
) -> None:
    """`mh push --undo` renames on the NAS too."""
    photo = _photo(runtime)
    photo.rename(photo.with_name("Renamed.jpg"))
    _lines, proof = backed_up(runtime)
    monkeypatch.setattr("media_hygiene.cli.cmd_push_flow.write_lines", lambda _: None)
    run_step(runtime, PushStep.UNDO, StepCall(TARGET, proof.run_id))
    assert _cover(runtime).made is None


def test_a_folder_moved_on_the_nas_is_seen_by_the_next_plan(
    runtime: Runtime, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Its files no longer found, whatever the user answers; another target: kept."""
    data = runtime.locations.data_dir
    monkeypatch.setattr("media_hygiene.cli.cmd_push_flow.write_lines", lambda _: None)
    monkeypatch.setattr("media_hygiene.cli.push_only.say_only_copies", lambda _: 0)
    other = data / "e" / "Other"
    other.mkdir()
    run_step(runtime, PushStep.PLAN, StepCall("E:\\Other"))
    assert _cover(runtime).target == TARGET
    (data / "e/Backup/C").rename(other / "C")
    _step(runtime, monkeypatch, PushStep.PLAN)
    assert _cover(runtime).made is None


def test_a_file_changed_on_the_nas_drops_the_listing_at_the_next_plan(
    runtime: Runtime, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Another size there: what was listed is no more."""
    monkeypatch.setattr("media_hygiene.cli.cmd_push_flow.write_lines", lambda _: None)
    _on_nas(runtime).write_bytes(b"changed by hand")
    _step(runtime, monkeypatch, PushStep.PLAN)
    assert _cover(runtime).made is None


def test_nothing_to_copy_proves_the_target_again(
    runtime: Runtime, monkeypatch: pytest.MonkeyPatch
) -> None:
    """`mh` stops after such a plan: its listing is the new one, nothing read twice."""
    before = _cover(runtime)
    read: list[Path] = []

    def spy(files: list[Path], threads: int) -> dict[Path, str]:
        """Count the files read back."""
        del threads
        read.extend(files)
        return {}

    monkeypatch.setattr(push_cover, "read_ends", spy)
    monkeypatch.setattr("media_hygiene.cli.cmd_push_flow.write_lines", lambda _: None)
    _step(runtime, monkeypatch, PushStep.PLAN)
    after = _cover(runtime)
    assert not read
    assert after.run_id != before.run_id
    assert after.files == before.files


def test_only_what_changed_is_read_back_again(
    runtime: Runtime, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A new date, a photo copied again: read; the others keep their digest."""
    _photo(runtime, SECOND).write_bytes(b"edited since")
    asked: list[list[Path]] = []

    def spy(files: list[Path], threads: int) -> dict[Path, str]:
        """Note the files read back, then read them."""
        asked.append(list(files))
        return nas_ends.read_ends(files, threads)

    monkeypatch.setattr(push_cover, "read_ends", spy)
    backed_up(runtime)
    assert asked == [[_on_nas(runtime, SECOND)]]
    held = _cover(runtime).files[str(_photo(runtime, SECOND)).casefold()]
    assert held.ends == partial_digest(_photo(runtime, SECOND))


def test_another_target_replaces_the_listing(runtime: Runtime) -> None:
    """`--to` elsewhere: only what that folder holds, no digest carried over."""
    other = runtime.locations.data_dir / "e" / "Other"
    other.mkdir()
    found = prepare_push(runtime, "E:\\Other", anyway=False)
    assert found.sides is not None
    target = push_target(runtime, "E:\\Other")
    push_cover.save_cover(runtime, push_cover.Found(found.run_id, target, found.sides))
    cover = _cover(runtime)
    assert cover.target == "E:\\Other"
    assert not cover.files


def test_the_time_to_read_back_is_bounded(tmp_path: Path) -> None:
    """No file is started once the time is over; an unreadable one is left out."""
    photo = tmp_path / "a.jpg"
    photo.write_bytes(b"a")
    gone = tmp_path / "gone.jpg"
    assert nas_ends.read_ends([photo, gone], 2) == {photo: partial_digest(photo)}
    assert not nas_ends.read_ends([photo], 2, seconds=0)


def test_files_left_unread_are_said_and_read_by_the_next_push(
    runtime: Runtime, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Out of time: kept without a digest, which claims nothing, then completed."""
    monkeypatch.setattr("media_hygiene.cli.cmd_push_flow.write_lines", lambda _: None)
    cover_file(runtime.locations.cache_dir).unlink()
    with monkeypatch.context() as patched:
        patched.setattr(push_cover, "read_ends", lambda _files, _threads: {})
        _step(runtime, monkeypatch, PushStep.PLAN)
    assert not any(held.ends for held in _cover(runtime).files.values())
    _step(runtime, monkeypatch, PushStep.PLAN)
    assert all(held.ends for held in _cover(runtime).files.values())


def test_the_photos_the_nas_lacks_are_counted_from_its_listing(
    runtime: Runtime, tmp_path: Path
) -> None:
    """A photo copied in with an old date counts; a backup folder, a broken one: no."""
    old = _photo(runtime, "Old.jpg")
    shutil.copyfile(_photo(runtime), old)
    os.utime(old, (1, 1))
    index = tmp_path / "index.sqlite"
    known = [_photo(runtime), old]
    backup = runtime.locations.data_dir / "f" / "Copies"
    with FactsRepository.open(index) as repository:
        for path in known:
            stat = path.stat()
            repository.connection.execute(
                "INSERT INTO files (path, size, mtime_ns) VALUES (?, ?, ?)",
                (str(path), stat.st_size, stat.st_mtime_ns),
            )
        repository.connection.execute(
            "INSERT INTO files (path, size, mtime_ns) VALUES (?, 1, 1)",
            (str(backup / "a.jpg"),),
        )
        repository.connection.execute(
            "INSERT INTO files (path, size, mtime_ns, broken_reason)"
            " VALUES ('/data/c/broken.jpg', 1, 1, 'unreadable')"
        )
        repository.connection.commit()
    there = {path: held.stat for path, held in _cover(runtime).files.items()}
    assert missing_there(index, there, (backup,)) == 1
    assert missing_there(index, there, ()) == 2
    assert missing_there(None, there, ()) is None


def test_windows_stand_in_leaves_the_listing_to_the_proof(runtime: Runtime) -> None:
    """Copies made but never proven: the listing in use is still the one before."""
    _photo(runtime, "New.jpg").write_bytes(b"new")
    before = _cover(runtime).run_id
    windows(runtime, list(plan_lines(prepare_push(runtime, TARGET, anyway=False))))
    cover = _cover(runtime)
    assert cover.run_id == before
    assert str(_photo(runtime, "New.jpg")).casefold() not in cover.files

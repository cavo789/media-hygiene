"""`mh pull` (0436): planned by the container, applied by a stand-in, proven, undone.

The stand-in does what `mh_pull.ps1.j2` does: the copies of the plan into the waiting
folder, then the renames the container ordered, never over a file. The backup is
compared before and after every run: it is never written.
"""

from __future__ import annotations

import shutil
from dataclasses import dataclass, replace
from typing import TYPE_CHECKING, Final

import pytest

from media_hygiene.actions.journal import read_journal
from media_hygiene.actions.kinds import Phase, Status
from media_hygiene.actions.runs import summarize
from media_hygiene.errors import JournalError, MountError
from media_hygiene.index.repository import FactsRepository
from media_hygiene.paths.mounts import MountTable
from media_hygiene.scan.hashing import full_digest
from media_hygiene.scan.progress import NullProgress
from media_hygiene.scan.skipped_dirs import PULL_STAGE
from media_hygiene.services.pull_journal import PullJob, record_pull
from media_hygiene.services.pull_lines import pull_lines, read_pull
from media_hygiene.services.pull_proof import close_pull, prove_pull
from media_hygiene.services.pull_run import prepare_pull
from media_hygiene.services.undo import undo_run
from media_hygiene.services.undo_guard import ensure_undo_ready
from tests.integration.test_push_run import PHOTOS, TARGET, backed_up, mounted
from tests.support.demo import build_demo
from tests.support.runtime import make_runtime

if TYPE_CHECKING:
    from collections.abc import Sequence
    from pathlib import Path

    from media_hygiene.paths.locations import Locations
    from media_hygiene.services.pull_proof import PullProof
    from media_hygiene.services.pull_run import PreparedPull
    from media_hygiene.services.runtime import Runtime

PHOTO: Final = "2019/Vacances/IMG_0002.jpg"


@dataclass(frozen=True, slots=True)
class Scene:
    """The demo's photos, pushed to the backup."""

    runtime: Runtime
    photos: Path
    backup: Path


@pytest.fixture(name="scene")
def fixture_scene(locations: Locations) -> Scene:
    """Build it; the whole run of `mh push` proven."""
    build_demo(locations.data_dir)
    runtime = mounted(locations)
    backed_up(runtime)
    data = locations.data_dir
    return Scene(runtime, data / PHOTOS, data / "e/Backup")


def facts(root: Path) -> dict[str, tuple[str, int]]:
    """Every file of a folder: its SHA-256 and its time."""
    return {
        path.relative_to(root).as_posix(): (full_digest(path), path.stat().st_mtime_ns)
        for path in root.rglob("*")
        if path.is_file()
    }


def copied(scene: Scene, lines: Sequence[str]) -> None:
    """The stand-in for robocopy: each copy of the plan into its waiting folder."""
    mapper = scene.runtime.mapper
    for line in lines:
        fields = line.split("\t")
        if fields[0] == "copy":
            source, into = map(mapper.to_container, fields[1:3])
            into.mkdir(parents=True, exist_ok=True)
            if not (into / fields[3]).exists():
                shutil.copy2(source / fields[3], into / fields[3])


def placed(scene: Scene, lines: Sequence[str]) -> None:
    """The stand-in for the renames: never over a file."""
    mapper = scene.runtime.mapper
    for line in lines:
        fields = line.split("\t")
        waiting = mapper.to_container(fields[1])
        if fields[0] == "drop":
            waiting.unlink()
            continue
        folder, file = map(mapper.to_container, fields[2:])
        folder.mkdir(parents=True, exist_ok=True)
        if not file.exists():
            waiting.rename(file)


def started(scene: Scene, *asked: str) -> tuple[PreparedPull, PullJob, list[str]]:
    """Plan and journal a run, as `mh pull` does once the user agreed."""
    prepared = prepare_pull(scene.runtime, TARGET, asked)
    lines = list(pull_lines(prepared))
    job = PullJob(scene.runtime, prepared.target, prepared.folders, prepared.run_id)
    record_pull(job, read_pull(lines))
    return prepared, job, lines


def pulled(scene: Scene, *asked: str) -> PullProof:
    """One whole run."""
    _prepared, job, lines = started(scene, *asked)
    copied(scene, lines)
    placed(scene, prove_pull(job))
    proof = close_pull(job)
    for folder in job.folders:
        shutil.rmtree(folder.point / PULL_STAGE, ignore_errors=True)
    return proof


def test_a_folder_lost_comes_back_the_same(scene: Scene) -> None:
    """Same SHA-256, same time; the backup untouched; the run in the history."""
    before, backup = facts(scene.photos), facts(scene.backup)
    shutil.rmtree(scene.photos)
    proof = pulled(scene)
    assert facts(scene.photos) == before
    assert facts(scene.backup) == backup
    assert (proof.copied, proof.failed) == (len(before), ())
    summary = summarize(scene.runtime.locations.journal_dir, proof.run_id)
    assert summary.kind is Phase.PULL
    assert not prepare_pull(scene.runtime, TARGET, ()).plan.copies


def test_only_what_is_missing_is_copied_and_an_edit_is_kept(scene: Scene) -> None:
    """A file edited on the PC stays as it is and is named; one lost comes back."""
    edited, lost = scene.photos / PHOTO, scene.photos / "2019/Vacances/IMG_0001.jpg"
    content = lost.read_bytes()
    edited.write_bytes(b"my edit")
    for twin in scene.photos.rglob("*"):
        if twin.is_file() and twin.read_bytes() == content:
            twin.unlink()
    prepared = prepare_pull(scene.runtime, TARGET, ())
    assert prepared.plan.kept == (f"C/Family Photos/{PHOTO}",)
    pulled(scene)
    assert edited.read_bytes() == b"my edit"
    assert lost.read_bytes() == content


def test_a_file_set_aside_on_purpose_does_not_come_back(scene: Scene) -> None:
    """What `.removed` holds is counted, never copied."""
    aside = scene.backup / ".removed/20260101-120000/C/Family Photos/gone.jpg"
    aside.parent.mkdir(parents=True)
    aside.write_bytes(b"set aside on purpose")
    shutil.rmtree(scene.photos)
    assert len(prepare_pull(scene.runtime, TARGET, ()).plan.removed) == 1
    pulled(scene)
    assert not list(scene.photos.rglob("gone.jpg"))


def test_a_file_moved_on_the_pc_is_not_copied_twice(scene: Scene) -> None:
    """`sort` renamed a folder: its files are recognised elsewhere."""
    (scene.photos / "2019").rename(scene.photos / "2019 - Holidays")
    plan = prepare_pull(scene.runtime, TARGET, ()).plan
    assert not plan.copies
    assert len(plan.moved) == 5


def test_a_copy_that_differs_is_erased_never_placed(scene: Scene) -> None:
    """The bytes changed on the way: not at its place, named, the others there."""
    place = scene.photos / PHOTO
    shutil.rmtree(scene.photos)
    _prepared, job, lines = started(scene)
    copied(scene, lines)
    waiting = scene.photos / PULL_STAGE / PHOTO
    waiting.write_bytes(b"x" * waiting.stat().st_size)
    orders = prove_pull(job)
    assert sum(line.startswith("drop\t") for line in orders) == 1
    placed(scene, orders)
    proof = close_pull(job)
    assert not place.exists()
    assert proof.failed == (scene.runtime.mapper.to_host(place),)
    assert proof.copied == len(facts(scene.backup)) - 1


def test_an_interrupted_copy_leaves_nothing_at_its_place(scene: Scene) -> None:
    """Windows stopped before the proof: the photos' folder holds none; run again."""
    before = facts(scene.photos)
    shutil.rmtree(scene.photos)
    _prepared, job, lines = started(scene)
    copied(scene, lines[: len(lines) // 2])
    here = [path for path in scene.photos.rglob("*") if path.is_file()]
    assert here
    assert all(PULL_STAGE in path.parts for path in here)
    states = {entry.status for entry in read_journal(job.journal)}
    assert states == {Status.PENDING}
    pulled(scene)
    assert facts(scene.photos) == before


def test_a_place_taken_meanwhile_is_never_written_over(scene: Scene) -> None:
    """A file appeared there between the plan and the rename: kept, the copy named."""
    place = scene.photos / PHOTO
    shutil.rmtree(scene.photos)
    _prepared, job, lines = started(scene)
    copied(scene, lines)
    orders = prove_pull(job)
    place.parent.mkdir(parents=True)
    place.write_bytes(b"mine")
    placed(scene, orders)
    proof = close_pull(job)
    assert place.read_bytes() == b"mine"
    assert proof.failed == (scene.runtime.mapper.to_host(place),)


def test_the_folder_of_a_lost_drive_goes_elsewhere(scene: Scene) -> None:
    r"""`--folder "C/Family Photos=D:\Back"`: the same files, at the new place."""
    before = facts(scene.photos)
    shutil.rmtree(scene.photos)
    pulled(scene, r"C/Family Photos=D:\Back")
    assert facts(scene.runtime.locations.data_dir / "d/Back") == before
    assert not scene.photos.exists()


@pytest.mark.parametrize(
    "asked", [r"C:\Nowhere", r"C/Family Photos=E:\Backup\Photos", r"C/Family Photos=E:"]
)
def test_a_folder_that_cannot_be_restored_is_refused(scene: Scene, asked: str) -> None:
    """Not in the backup, inside it, or around it."""
    with pytest.raises(MountError):
        prepare_pull(scene.runtime, TARGET, (asked,))


def test_a_target_that_is_gone_is_refused(scene: Scene) -> None:
    """The backup folder missing or empty: nothing is planned."""
    shutil.rmtree(scene.backup)
    with pytest.raises(MountError):
        prepare_pull(scene.runtime, TARGET, ())


def test_a_run_is_started_once(scene: Scene) -> None:
    """A second `start` of the same run would journal its copies twice."""
    shutil.rmtree(scene.photos)
    _prepared, job, lines = started(scene)
    with pytest.raises(JournalError):
        record_pull(job, read_pull(lines))


def test_the_index_proves_without_reading_the_backup_again(
    scene: Scene, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A digest the audit knew: the backup's file is not hashed."""
    index = scene.runtime.index_file
    assert index is not None
    index.parent.mkdir(parents=True, exist_ok=True)
    with FactsRepository.open(index) as repository:
        for path in scene.photos.rglob("*"):
            if path.is_file():
                stat = path.stat()
                repository.connection.execute(
                    "INSERT INTO files (path, size, mtime_ns, full_digest) "
                    "VALUES (?, ?, ?, ?)",
                    (str(path), stat.st_size, stat.st_mtime_ns, full_digest(path)),
                )
        repository.connection.commit()
    before = facts(scene.photos)
    shutil.rmtree(scene.photos)
    read: list[Path] = []

    def hashed(path: Path) -> str:
        read.append(path)
        return full_digest(path)

    monkeypatch.setattr("media_hygiene.services.pull_proof.full_digest", hashed)
    pulled(scene)
    assert facts(scene.photos) == before
    assert not [path for path in read if path.is_relative_to(scene.backup)]


def test_undo_removes_the_copies_but_those_edited_since(scene: Scene) -> None:
    """`mh undo <run>`: the bytes proven go, a photo edited since stays."""
    shutil.rmtree(scene.photos)
    proof = pulled(scene)
    edited = scene.photos / PHOTO
    edited.write_bytes(b"edited since")
    backup = facts(scene.backup)
    undo_run(scene.runtime, proof.run_id, NullProgress())
    assert list(facts(scene.photos)) == [PHOTO]
    assert facts(scene.backup) == backup


def test_undo_refuses_a_folder_that_is_not_mounted(scene: Scene) -> None:
    """The folder restored is not one of the photo folders: said, not "gone"."""
    shutil.rmtree(scene.photos)
    proof = pulled(scene)
    locations = scene.runtime.locations
    other = MountTable(frozenset({locations.data_dir / "d/Other"}), (), ())
    runtime = replace(make_runtime(locations), mounts=other)
    with pytest.raises(MountError):
        ensure_undo_ready(runtime, [proof.run_id])

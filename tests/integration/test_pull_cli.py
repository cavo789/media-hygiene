"""`mh pull` typed: the hidden steps through the command line, lines in and out (0436).

What `mh.ps1` does between two steps is played by the stand-in of `test_pull_run.py`.
"""

from __future__ import annotations

import shutil
from hashlib import sha256
from typing import TYPE_CHECKING

from media_hygiene.cli.app import build_app
from media_hygiene.paths.mounts import MountTable
from media_hygiene.scan.skipped_dirs import PULL_STAGE
from tests.integration.test_pull_run import PHOTO, Scene, copied, facts, placed
from tests.integration.test_push_run import PHOTOS, TARGET, backed_up, mounted
from tests.support.cli import run

if TYPE_CHECKING:
    import pytest
    from typer.testing import CliRunner, Result

    from media_hygiene.paths.locations import Locations


def _scene(locations: Locations, monkeypatch: pytest.MonkeyPatch) -> Scene:
    """The demo pushed; the command line sees the two folders `mh` mounts."""
    runtime = mounted(locations)
    backed_up(runtime)
    monkeypatch.setattr(MountTable, "current", lambda: runtime.mounts)
    data = locations.data_dir
    return Scene(runtime, data / PHOTOS, data / "e/Backup")


def _step(cli: CliRunner, *words: str, lines: str = "") -> Result:
    """One step, its stdout apart from its messages."""
    result = cli.invoke(
        build_app(),
        ["pull-step", *words, "--to", TARGET],
        input=lines,
        catch_exceptions=False,
    )
    assert result.exit_code == 0, result.stderr
    return result


def test_every_step_runs_in_the_order_of_the_launcher(
    cli: CliRunner, locations: Locations, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Folders, plan, start, prove, done; then the plan alone has nothing to copy."""
    scene = _scene(locations, monkeypatch)
    before = facts(scene.photos)
    shutil.rmtree(scene.photos)
    folder = "C/Family Photos=C:\\Family Photos"
    assert _step(cli, "folders").stdout == f"folder\t{folder}\tC:\\Family Photos\n"
    plan = _step(cli, "plan", "--folder", folder)
    assert "To copy back" in plan.stderr
    lines = plan.stdout.splitlines()
    run_id = lines[0].split("\t")[1]
    _step(cli, "start", "--folder", folder, lines=plan.stdout)
    copied(scene, lines)
    proven = _step(cli, "prove", "--run", run_id, "--folder", folder)
    placed(scene, proven.stdout.splitlines())
    done = _step(cli, "done", "--run", run_id, "--folder", folder)
    assert f"mh undo {run_id}" in done.stderr or f"undo {run_id}" in done.stderr
    shutil.rmtree(scene.photos / PULL_STAGE)
    assert facts(scene.photos) == before
    typed = run(cli, "pull", "--from", TARGET)
    assert typed.exit_code == 0, typed.output
    assert "no file of the backup is missing" in typed.output


def test_the_command_alone_shows_the_plan_and_names_the_edits(
    cli: CliRunner, locations: Locations, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Nothing is written; a file edited, one set aside, one lost are told apart."""
    scene = _scene(locations, monkeypatch)
    (scene.photos / PHOTO).write_bytes(b"my edit")
    aside = scene.backup / ".removed/20260101-120000/C/Family Photos/gone.jpg"
    aside.parent.mkdir(parents=True)
    aside.write_bytes(b"set aside on purpose")
    (scene.photos / "2019/Vacances/IMG_0003.jpg").unlink(missing_ok=True)
    before = facts(locations.data_dir)
    output = run(cli, "pull", "--from", TARGET, "--folder", "C:\\Family Photos").output
    assert "Another version on the PC: left alone" in output
    assert "IMG_0002.jpg" in output
    assert "1 file set aside on purpose stays in" in output
    assert facts(locations.data_dir) == before


def test_a_try_runs_through_the_command_line(
    cli: CliRunner, locations: Locations, monkeypatch: pytest.MonkeyPatch
) -> None:
    """`mh pull --try`: drawn, copied as Windows does, compared, said."""
    scene = _scene(locations, monkeypatch)
    into = ("--into", "C:\\Temp\\mh-try-1\\.mh-pull")
    before = facts(scene.photos), facts(scene.backup)
    drawn = _step(cli, "try", *into)
    assert "drawn at random" in drawn.stderr
    for line in drawn.stdout.splitlines():
        _copy, folder, waiting, name, *_rest = line.split("\t")
        there = scene.runtime.mapper.to_container(waiting)
        there.mkdir(parents=True)
        shutil.copy2(scene.runtime.mapper.to_container(folder) / name, there / name)
    said = _step(cli, "tried", *into, lines=drawn.stdout).stderr
    assert "photos came back, byte for byte (SHA-256)" in " ".join(said.split())
    assert (facts(scene.photos), facts(scene.backup)) == before


def test_the_copy_of_the_archives_is_noted_through_the_command_line(
    cli: CliRunner, locations: Locations
) -> None:
    """`backup-sent`: what Windows read back on stdin; a wrong digest is refused."""
    assert run(cli, "audit").exit_code == 0
    assert run(cli, "backup").exit_code == 0
    archive = next(locations.backups_dir.glob("mh-backup-*.zip"))
    size, digest = archive.stat().st_size, sha256(archive.read_bytes()).hexdigest()
    words = ["backup-sent", "--to", "E:\\Copies"]
    wrong = cli.invoke(build_app(), words, input=f"{archive.name}\t{size}\t0\n")
    assert wrong.exit_code == 1
    assert not (locations.cache_dir / "backup-sent.json").exists()
    good = cli.invoke(build_app(), words, input=f"{archive.name}\t{size}\t{digest}\n")
    assert good.exit_code == 0, good.output
    assert "read back (SHA-256)" in " ".join(good.output.split())
    line = next(
        row for row in run(cli, "status").output.splitlines() if "tool's memory" in row
    )
    assert "🟢" in line

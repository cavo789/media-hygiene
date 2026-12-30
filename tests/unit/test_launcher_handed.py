"""0813: `mh` hands its folders to the home page, a file mounted in `/cache`."""

from __future__ import annotations

import shlex
from typing import TYPE_CHECKING, Final

from media_hygiene.paths.docker_run import Shell
from media_hygiene.services.folders_handed import (
    HANDED_FOLDER,
    HANDED_NAME,
    FolderState,
    HandedFolders,
)
from media_hygiene.services.launcher import (
    LauncherCommands,
    launcher_script,
    render_script,
)
from media_hygiene.services.launcher_backups import with_backups
from media_hygiene.services.launcher_folders import FolderChoice, with_folders
from tests.support.host_bash import fake_program, run_bash
from tests.unit.test_launcher_ascii import expanded
from tests.unit.test_launcher_folders import _runtime

if TYPE_CHECKING:
    import subprocess
    from pathlib import Path

_COMMANDS: Final = LauncherCommands(
    ("audit", "home"), (), ("home",), (), 8088, backups=("audit",)
)
_NAS: Final = "\\\\192.168.0.27\\Photos"
# Each `docker run` keeps its words, one line per run.
_FAKE: Final = 'docker() { printf "%s|" "$@" >> "$HOME/calls"; echo >> "$HOME/calls"; }'


def _script(shell: Shell, choice: FolderChoice) -> str:
    """The script of these folders, rendered."""
    runtime = _runtime()
    script = with_folders(runtime, launcher_script(runtime, shell, _COMMANDS), choice)
    return render_script(with_backups(runtime, script, choice.backups))


def _mh(
    tmp_path: Path, choice: FolderChoice, line: str
) -> subprocess.CompletedProcess[str]:
    """Load the `mh.sh` of these folders and run `line`, `docker` faked."""
    path = tmp_path / "mh.sh"
    path.write_text(_script(Shell.BASH, choice), "utf-8")
    # A browser on every machine, as on CI's: the wait for the page must end too.
    fake_program(tmp_path / "bin", "xdg-open", "true")
    code = f"{_FAKE}\nsource {shlex.quote(str(path))}\n{line}"
    env = {"HOME": str(tmp_path), "PATH": f"{tmp_path / 'bin'}:/usr/bin:/bin"}
    return run_bash(code, env)


def _handed(tmp_path: Path) -> HandedFolders:
    """The file `mh` wrote, read as the page reads it."""
    file = tmp_path / "media-hygiene" / HANDED_FOLDER / HANDED_NAME
    assert not file.with_name(f"{HANDED_NAME}.new").exists()
    return HandedFolders.model_validate_json(file.read_bytes())


def test_bash_hands_every_folder_found_or_not(tmp_path: Path) -> None:
    """Accents, spaces, quotes kept; a disk gone still listed; the folder mounted."""
    photos = tmp_path / 'L\'été "2019" \\ $HOME'
    gone, backup = tmp_path / "Old disk", tmp_path / "Backup"
    photos.mkdir()
    backup.mkdir()
    choice = FolderChoice((str(photos), str(gone)), backups=(str(backup),))
    # `_mh_tab`: no tab to open; in the background, it would be waited for (CI, PR 93).
    done = _mh(tmp_path, choice, "_mh_tab=1 _mh_detach=x mh home")
    handed = _handed(tmp_path)
    assert [(folder.path, folder.state) for folder in handed.photos] == [
        (str(photos), FolderState.FOUND),
        (str(gone), FolderState.ABSENT),
    ], done.stderr
    assert [folder.path for folder in handed.backups] == [str(backup)]
    assert handed.quarantines
    calls = (tmp_path / "calls").read_text("utf-8")
    host = tmp_path / "media-hygiene" / HANDED_FOLDER
    assert f"|-v|{host}:/cache/{HANDED_FOLDER}:ro|" in calls
    assert f"|-v|{gone}:" not in calls  # the container cannot see it by itself


def test_bash_hands_one_folder_as_a_list_and_only_to_the_home_page(
    tmp_path: Path,
) -> None:
    """No backup: an empty list; `mh audit` neither writes nor mounts it."""
    (tmp_path / "Photos").mkdir()
    choice = FolderChoice((str(tmp_path / "Photos"),))
    _mh(tmp_path, choice, "mh audit")
    assert not (tmp_path / "media-hygiene" / HANDED_FOLDER).exists()
    assert HANDED_FOLDER not in (tmp_path / "calls").read_text("utf-8")
    _mh(tmp_path, choice, "mh home")
    handed = _handed(tmp_path)
    assert len(handed.photos) == 1
    assert handed.backups == ()


def test_bash_opens_the_page_when_the_list_cannot_be_written(tmp_path: Path) -> None:
    """A file in place of the folder: the page starts, without the mount."""
    (tmp_path / "Photos").mkdir()
    (tmp_path / "media-hygiene").mkdir()
    (tmp_path / "media-hygiene" / HANDED_FOLDER).write_text("", "utf-8")
    _mh(tmp_path, FolderChoice((str(tmp_path / "Photos"),)), "mh home")
    calls = (tmp_path / "calls").read_text("utf-8")
    assert "|home|" in calls
    assert HANDED_FOLDER not in calls


def test_powershell_writes_utf8_without_a_mark_then_moves_it_into_place() -> None:
    """5.1: `[IO.File]`, never `Set-Content -Encoding UTF8`; no compiled type."""
    choice = FolderChoice(("C:\\Photos\\Été",), backups=("D:\\Backup", _NAS))
    text = _script(Shell.POWERSHELL, choice)
    assert text.isascii()
    back = expanded(text)
    start = back.index("function global:_mh_hand($nas = $null) {")
    hand = back[start : back.index("\n}\n", start)]
    assert '$photos = @(foreach ($folder in @("C:\\Photos\\Été"))' in hand
    assert '@("D:\\Backup", "\\\\192.168.0.27\\Photos")' in hand
    write = hand.index("[IO.File]::WriteAllText(")
    assert "(New-Object Text.UTF8Encoding($false))" in hand[write:]
    assert write < hand.index('Move-Item -LiteralPath "$file.new"')
    assert "Add-Type" not in hand
    # A window that shared no stick holds no list: [], never [null] (0788).
    kept = "@($global:MediaHygieneRemovable | Where-Object { $_ })"
    assert f"removable = {kept}" in hand
    assert (
        "if ($command -eq 'home' -and (_mh_hand $nas)) { $handed = @('-v', "
        f'"$HOME\\media-hygiene\\{HANDED_FOLDER}:/cache/{HANDED_FOLDER}:ro") }}'
    ) in back
    assert "                @handed `\n" in back
    assert "$made.shares += $unc" in back
    assert back.index("    . $file\n") < back.index("    $null = _mh_hand  #")

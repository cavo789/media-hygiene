"""`mh pull --try` (0776) and the note of the archives' copy (0700) in `mh.ps1`.

The functions run for real in PowerShell, on stubs of Docker and robocopy; where `pwsh`
is not installed (the devcontainer), their text only is checked.
"""

from __future__ import annotations

from typing import TYPE_CHECKING, Final

import pytest

from media_hygiene.constants import BACKUP_SENT, Locale
from media_hygiene.i18n import using
from media_hygiene.scan.skipped_dirs import PULL_STAGE
from media_hygiene.services.launcher import (
    LauncherCommands,
    launcher_script,
    render_script,
)
from media_hygiene.services.pull_lines import PullStep
from tests.support.powershell import needs_pwsh, run_powershell
from tests.unit.test_launcher_ascii import accented_runtime

if TYPE_CHECKING:
    from collections.abc import Sequence

_COMMANDS: Final = LauncherCommands(("audit", "menu"), (), (), ("menu",), 8088)
_ARCHIVES: Final = "$HOME\\media-hygiene\\backups"
_COMMON: Final = r"""
$said = New-Object Collections.ArrayList
$ran = New-Object Collections.ArrayList
function Write-Host($text) { $null = $script:said.Add("$text") }
"""
# `$answers`: what each step of the container returns; `$null`: it failed.
_TRY: Final = r"""
$run = @{ target = 'T'; mounts = @() }
$answers = @{ try = @("copy`tfrom`tinto`ta.jpg`t1`t1`tC/a.jpg"); tried = @() }
$temp = ''
$copy = { }
function _mh_pull_data($places) {
    $script:temp = Split-Path -Parent $places[0]
    return '-v', $places[0]
}
function _mh_push_docker($lines, $run, $words) {
    $into = $words[2]
    $what = "$($words[0]) lines=$(@($lines).Count) data=$(@($run.data).Count)"
    $where = "stage=$(Split-Path -Leaf $into) there=$(Test-Path -LiteralPath $into)"
    $null = $script:ran.Add("$what $where")
    $answer = $script:answers[$words[0]]
    if ($null -eq $answer) { return $null }
    return ,$answer
}
function _mh_pull_copy($copies, $threads) {
    $null = $script:ran.Add("copy $($copies.Count) $($copies[0][3])")
    [IO.File]::WriteAllText((Join-Path $script:temp 'a.jpg'), 'a')
    & $script:copy
}
"""
_TRY_END: Final = r"""
@{ said = @($said); ran = @($ran); code = $global:LASTEXITCODE
   left = (Test-Path -LiteralPath $temp); drawn = [bool]$temp } | ConvertTo-Json
"""
_KEEP: Final = r"""
$root = Join-Path ([IO.Path]::GetTempPath()) ([Guid]::NewGuid().ToString('N'))
$here = Join-Path $root 'here'
$nas = Join-Path $root 'nas'
$null = New-Item -ItemType Directory -Force -Path $here, $nas
function Archive($folder, $name, $text, $day) {
    $file = Join-Path $folder $name
    [IO.File]::WriteAllText($file, $text)
    (Get-Item -LiteralPath $file).LastWriteTime = [DateTime]::new(2026, 12, $day)
}
Archive $here 'mh-backup-1.zip' 'one' 1
Archive $here 'mh-backup-2.zip' 'two' 2
Archive $nas 'mh-backup-0.zip' 'old' 1
$noted = @()
function _mh_push_docker($lines, $run, $words) {
    $mount = $run.mounts[1] -replace '^.*:(/.*)$', '$1'
    $null = $script:ran.Add("$($run.step) to=$($run.target -eq $script:nas) $mount")
    $script:noted = @($lines)
    if ($script:refused) { return $null }
    return ,@()
}
"""
_KEEP_END: Final = r"""
$there = @(Get-ChildItem -LiteralPath $nas | ForEach-Object { $_.Name } | Sort-Object)
@{ said = @($said); ran = @($ran); code = $global:LASTEXITCODE
   noted = @($noted); there = $there } | ConvertTo-Json
"""


def _script(locale: Locale = Locale.EN) -> str:
    """The rendered `mh.ps1`."""
    with using(locale):
        return render_script(launcher_script(accented_runtime(), None, _COMMANDS))


def _functions(names: Sequence[str]) -> str:
    """Some functions of the script, whole."""
    text = _script()
    found = []
    for name in names:
        start = text.index(f"function global:_mh_{name}(")
        found.append(text[start : text.index("\n}\n", start) + 3])
    return "\n".join(found)


def _tried(steps: str = "") -> dict[str, object]:
    """Run `_mh_pull_try` after these steps."""
    call = f"{steps}\ntry {{ _mh_pull_try $run }} catch {{ }}"
    code = _functions(["pull_try"])
    return run_powershell(f"{code}\n{_COMMON}\n{_TRY}\n{call}\n{_TRY_END}")


def _kept(steps: str = "") -> dict[str, object]:
    """Run `_mh_keep_after` after these steps."""
    code = _functions(["keep_after", "keep_note", "keep_copy"])
    code = code.replace(_ARCHIVES, "$($script:here)")
    call = f"{steps}\n_mh_keep_after @{{ other = $nas; command = 'backup' }}"
    return run_powershell(f"{code}\n{_COMMON}\n{_KEEP}\n{call}\n{_KEEP_END}")


def test_the_try_writes_only_in_a_temporary_folder() -> None:
    """Under %TEMP%, a name scans skip; the only folder removed; removed at the end."""
    text = _script()
    assert "if ($try) { _mh_pull_try $run } else { _mh_pull_run $run $asked }" in text
    body = _functions(["pull_try"])
    assert "[IO.Path]::GetTempPath()" in body
    assert f"Join-Path $temp '{PULL_STAGE}'" in body
    erased = [line for line in body.splitlines() if "Remove-Item" in line]
    assert len(erased) == 1
    assert "-LiteralPath $temp -Recurse" in erased[0]
    assert body.index("} finally {") < body.index("Remove-Item")
    for word in ("_ask ", "[IO.File]::Move", "$run.target", f"'{PullStep.START}'"):
        assert word not in body


@needs_pwsh
def test_the_try_draws_copies_compares_then_removes() -> None:
    """In that order, the lines drawn given back; nothing left."""
    done = _tried()
    assert done["ran"] == [
        f"try lines=0 data=2 stage={PULL_STAGE} there=True",
        "copy 1 a.jpg",
        f"tried lines=1 data=2 stage={PULL_STAGE} there=True",
    ]
    assert (done["code"], done["left"], done["drawn"]) == (0, False, True)


@needs_pwsh
@pytest.mark.parametrize(
    "steps",
    [
        "$answers.try = $null",  # no photo there, the NAS gone
        "$answers.tried = $null",  # a photo did not come back
        "$copy = { throw 'Ctrl+C' }",
    ],
)
def test_a_try_that_fails_leaves_nothing_behind(steps: str) -> None:
    """The temporary folder removed whatever happened, never a success."""
    done = _tried(f"$global:LASTEXITCODE = 5; {steps}")
    assert done["left"] is False
    assert done["drawn"] is True
    assert done["code"] != 0


def test_the_copy_of_the_archives_is_noted_once_read_back() -> None:
    """Never after a copy that failed: `return` comes first."""
    body = _functions(["keep_after"])
    assert body.index("return }\n    foreach") < body.index("_mh_keep_note $other")
    note = _functions(["keep_note"])
    assert "Get-FileHash -LiteralPath $file.FullName -Algorithm SHA256" in note
    assert f"step = '{BACKUP_SENT}'" in note
    assert ':/backups:ro"' in note


@needs_pwsh
def test_the_newest_archive_there_is_hashed_for_the_container() -> None:
    """The archives of the other folder, listed again; the rotated one removed."""
    done = _kept()
    digest = "3FC4CCFE745870E2C0D99F71F30FF0656C8DEDD41CC1D7D3D376B0DBE685E2F3"
    assert done["noted"] == ["mh-backup-1.zip\t3\t", f"mh-backup-2.zip\t3\t{digest}"]
    assert done["ran"] == [f"{BACKUP_SENT} to=True /backups:ro"]
    assert done["there"] == ["mh-backup-1.zip", "mh-backup-2.zip"]


@needs_pwsh
def test_a_copy_the_container_refuses_is_said() -> None:
    """The archive stays on this PC only, as far as anyone can tell."""
    done = _kept("$refused = $true")
    assert done["code"] == 1
    said = done["said"]
    assert isinstance(said, list)
    assert "failed" in str(said[-1])


@needs_pwsh
def test_a_copy_that_failed_is_never_noted() -> None:
    """An archive missing there after the copy: no step of the container."""
    done = _kept("function _mh_keep_copy($from, $into) { return 0 }")
    assert done["ran"] == []
    assert done["noted"] == []

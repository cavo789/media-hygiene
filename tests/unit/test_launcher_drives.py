r"""What comes and goes while `mh`'s home page runs: a NAS, a USB stick, another window.

TODOs 0787 (a NAS off is taken back), 0788 (`mh eject E:`), 0790 (a page typed in
another window opens on the home server running). The functions run for real in
PowerShell, on stubs of Windows, WSL and Docker; where `pwsh` is not installed (the
devcontainer), their text only is checked. The bash `mh` runs with a fake `docker`.
"""

from __future__ import annotations

import json
from dataclasses import replace
from typing import TYPE_CHECKING, Final

import pytest

from media_hygiene.constants import ExitCode
from media_hygiene.paths.docker_run import Shell, Volume
from media_hygiene.paths.mounts import MountTable
from media_hygiene.review.home_eject_api import EJECT_PATH
from media_hygiene.review.step_watch import WATCH
from media_hygiene.search.app import SEARCH_PAGE_PATH
from media_hygiene.services.eject_state import EJECT_FILE
from media_hygiene.services.launcher import (
    LauncherCommands,
    launcher_script,
    render_script,
)
from media_hygiene.services.launcher_nas import nas_share
from tests.support.host_bash import bash_mh, fake_program, run_bash
from tests.support.powershell import needs_pwsh, run_powershell
from tests.support.runtime import make_locations, make_runtime

if TYPE_CHECKING:
    from pathlib import Path

_COMMANDS: Final = LauncherCommands(
    names=("audit", "home", "library", "eject"),
    writers=(),
    pages=("home", "library"),
    data=(),
    port=8088,
)
_START: Final = "function global:_mh_out("
# `$plugged`: the drives Windows shows; `$users`: the containers using E:; `$page`: what
# the home server answers; `$umount`: the exit code of the VM's `umount`.
_STUBS: Final = r"""
$HOME_REPORTS = Split-Path -Parent "@FILE@"
$null = New-Item -ItemType Directory -Force -Path $HOME_REPORTS
Get-ChildItem -LiteralPath $HOME_REPORTS -Force | Remove-Item -Force
$said = New-Object Collections.ArrayList
$ran = New-Object Collections.ArrayList
$plugged = @('E')
$users = @()
$umount = 0
$page = @{ text = '{"busy": false}' }
$kind = 'Removable'
function Write-Host($text) { $null = $script:said.Add("$text") }
function Start-Sleep { if ($script:sleeping) { & $script:sleeping } }
function Start-Process($url) { Ran "open $url" }
function Ran($line) { $null = $script:ran.Add($line) }
function Test-Path($LiteralPath) {
    if ($LiteralPath -match '^([A-Z]):\\$') {
        return $script:plugged -contains $Matches[1]
    }
    return Microsoft.PowerShell.Management\Test-Path -LiteralPath $LiteralPath
}
function Get-Volume { [pscustomobject]@{ DriveType = $script:kind } }
function docker {
    $global:LASTEXITCODE = 0
    Ran "docker $args"
    return $script:users
}
function wsl.exe { $global:LASTEXITCODE = $script:umount; Ran 'umount' }
function _mh_page_says { return $script:page }
function _mh_started($id) { return $script:since }
function Say-File($name, $text) {
    [IO.File]::WriteAllText((Join-Path $HOME_REPORTS $name), $text)
}
"""
_RESULT: Final = r"""
$state = Join-Path $HOME_REPORTS '@EJECT@'
$left = ''
if (Test-Path -LiteralPath $state) { $left = [IO.File]::ReadAllText($state) }
@{ said = @($said); ran = @($ran); code = $global:LASTEXITCODE; state = $left
   out = @($out); eject = "$global:MediaHygieneEject" } | ConvertTo-Json -Depth 4
"""


def _script(tmp_path: Path, shell: Shell = Shell.POWERSHELL) -> str:
    """The script, a stick and a NAS among its folders."""
    runtime = replace(
        make_runtime(make_locations(tmp_path)), mounts=MountTable(frozenset())
    )
    script = launcher_script(runtime, shell, _COMMANDS)
    data = runtime.locations.data_dir
    share = nas_share(data, "\\\\NAS\\Old")
    assert share is not None
    stick = Volume("E:\\Photos", data / "e" / "Photos")
    if shell is Shell.POWERSHELL:
        script = replace(script, data=(stick,), nas=(share,))
    return render_script(script)


def _run(tmp_path: Path, steps: str, start: str = _START) -> dict[str, object]:
    """Run steps on the rendered functions, then read what they said and did."""
    script = _script(tmp_path)
    line = next(row for row in script.splitlines() if "Split-Path -Parent" in row)
    file = line.split('"')[1].replace("\\", "/")
    stubs = _STUBS.replace("@FILE@", file)
    code = script[script.index(start) :].replace(line.split('"')[1], file)
    result = _RESULT.replace("@EJECT@", EJECT_FILE)
    program = f"{code}\n{stubs}\n{steps}\n{result}"
    return run_powershell(program)


def _out(result: dict[str, object]) -> list[object]:
    """What the steps noted, in order."""
    found = result["out"]
    assert isinstance(found, list)
    return found


def _said(result: dict[str, object]) -> str:
    """Every line said, one text."""
    said = result["said"]
    assert isinstance(said, list)
    return " / ".join(str(line) for line in said)


@needs_pwsh
@pytest.mark.parametrize(
    ("steps", "words"),
    [
        ("_mh_eject", "mh eject <drive>"),
        ("_mh_eject Photos", "mh eject <drive>"),
        ("$plugged = @(); _mh_eject E:", "not plugged in"),
        ("$kind = 'Fixed'; _mh_eject E:", "is a fixed disk"),
        ("$users = @('abc'); _mh_eject E:", "is used by an mh command"),
        (
            (
                f"$users = @('abc'); Say-File '{WATCH.cid}' 'abcdef';"
                " $page = @{ text = '{\"busy\": true}' }; _mh_eject E:"
            ),
            "is working on your photos",
        ),
        (
            (
                f"$users = @('abc'); Say-File '{WATCH.cid}' 'abcdef';"
                " $page = $null; _mh_eject E:"
            ),
            "is working on your photos",
        ),
        (
            (
                f"$users = @('abc'); Say-File '{WATCH.cid}' 'abcdef';"
                f" Say-File '{WATCH.running}' '{{}}'; _mh_eject E:"
            ),
            "is working on your photos",
        ),
        ("$umount = 1; _mh_eject E:", "still holds E:"),
    ],
)
def test_eject_refuses(tmp_path: Path, steps: str, words: str) -> None:
    """A fixed disk, a drive in use, a step running: said, nothing released."""
    result = _run(tmp_path, steps)
    assert words in _said(result)
    assert result["code"] in (1, 2)
    assert "Windows let go" not in _said(result)
    assert not result["eject"]
    ran = result["ran"]
    assert isinstance(ran, list)
    assert ("umount" in ran) is ("umount = 1" in steps)


@needs_pwsh
def test_eject_says_remove_it_only_once_windows_let_go(tmp_path: Path) -> None:
    """Released, then the drive leaves; still there after the wait: never said."""
    leaves = _run(tmp_path, "$sleeping = { $script:plugged = @() }; _mh_eject e")
    said = _said(leaves)
    assert said.index("E: is released") < said.index("Windows let go")
    assert leaves["code"] == 0
    stays = _run(
        tmp_path,
        "$body = (Get-Command _mh_eject).ScriptBlock.ToString() -replace"
        " 'AddSeconds\\(120\\)', 'AddSeconds(1)';"
        " Set-Item function:global:_mh_eject ([scriptblock]::Create($body));"
        " _mh_eject E:",
    )
    assert "is still there" in _said(stays)
    assert "Windows let go" not in _said(stays)
    assert stays["code"] == 1


@needs_pwsh
def test_the_home_page_s_own_window_is_told_to_release(tmp_path: Path) -> None:
    """Its step: the watch stops the server; from another window: asked by the files."""
    held = f"$users = @('abc'); Say-File '{WATCH.cid}' 'abcdef';"
    inside = _run(
        tmp_path,
        held + f" Say-File '{WATCH.running}' '{{}}';"
        " $global:MediaHygieneKept = @{}; _mh_eject E:",
    )
    assert (inside["eject"], inside["code"]) == ("E", 0)
    assert "umount" not in str(inside["ran"])  # the server still holds the drive
    other = _run(
        tmp_path,
        held + " $sleeping = {"
        f" $asked = Join-Path $HOME_REPORTS '{WATCH.now}';"
        " if (Test-Path -LiteralPath $asked) {"
        "  $script:out = [IO.File]::ReadAllText($asked);"
        "  Remove-Item -LiteralPath $asked -Force; _mh_eject_end 'E' }"
        " else { $script:plugged = @() } }; _mh_eject E:",
    )
    out = other["out"]
    assert isinstance(out, list)
    asked = json.loads(out[0])
    assert (asked["words"], asked["quiet"]) == (["eject", "E:"], True)
    assert "Windows let go" in _said(other)
    assert other["code"] == 0


@needs_pwsh
def test_the_watching_window_stops_the_server_then_releases(tmp_path: Path) -> None:
    """The page's button, the whole way: server stopped, drive let go."""
    steps = f"""
function mh {{
    if ($args[0] -eq 'eject') {{ _mh_eject $args[1]; return }}
    Say-File '{WATCH.cid}' 'abcdef'
    Say-File '{WATCH.now}' '{{"id": "s1", "quiet": true, "words": ["eject", "E:"]}}'
    $global:MediaHygieneHeld = @{{ browser = $null }}
    $global:LASTEXITCODE = 0
}}
function _mh_browse_stop {{ }}
function Start-Process {{
    $waiter = [pscustomobject]@{{ HasExited = $false }}
    $waiter | Add-Member ScriptMethod WaitForExit {{ }} -PassThru
}}
$users = @('abc')
_mh_watch
$out = @([IO.File]::ReadAllText((Join-Path $HOME_REPORTS '{WATCH.done}')))
$out += _mh_out 'E:\\Photos'
"""
    result = _run(tmp_path, steps, "function global:_mh_watch {")
    assert result["code"] == int(ExitCode.REMOUNT)
    done, taken_out = _out(result)
    assert json.loads(str(done)) == {"id": "s1", "code": 0}
    assert taken_out is True
    ran = result["ran"]
    assert isinstance(ran, list)
    assert ran[-2:] == ["docker stop abcdef", "umount"]
    assert json.loads(str(result["state"])) == {"drive": "E", "state": "released"}


@needs_pwsh
def test_a_drive_taken_out_is_out_until_it_left_and_came_back(tmp_path: Path) -> None:
    """Released, still in: out. Gone: said to the page. Plugged in again: a drive."""
    steps = """
$out = New-Object Collections.ArrayList
function Note { $null = $out.Add("$(_mh_out 'E:\\Photos')$(_mh_there 'E:\\')") }
_mh_eject_end 'E'; Note
_mh_out_tick; Note
$plugged = @(); _mh_out_tick; Note
$file = Join-Path $HOME_REPORTS '@EJECT@'
$null = $out.Add([IO.File]::ReadAllText($file))
_mh_out_tick
$plugged = @('E'); _mh_out_tick; Note
""".replace("@EJECT@", EJECT_FILE)
    result = _run(tmp_path, steps)
    first, still, gone, state, back = _out(result)
    assert first == still == gone == "TrueFalse"
    assert json.loads(str(state)) == {"drive": "E", "state": "gone"}
    assert back == "FalseTrue"
    assert result["state"] == ""
    assert _said(result).count("Windows let go of E:") == 1


_FAKE_NAS: Final = r"""
$now = 0
$connected = $false
$asked = 0
function New-Object($TypeName) {
    if ("$TypeName" -notmatch 'TcpClient') {
        return Microsoft.PowerShell.Utility\New-Object $TypeName
    }
    $script:asked++
    $client = [pscustomobject]@{ Connected = $script:connected }
    $client | Add-Member ScriptMethod BeginConnect {
        return [pscustomobject]@{ IsCompleted = $script:connected }
    }
    $client | Add-Member ScriptMethod Close { }
    return $client
}
$missed = @(_mh_nas_missed @{ off = @('NAS', 'NAS') })
function Due { $missed[0].next = [DateTime]::UtcNow.AddSeconds(-1) }
function Late { $missed[0].until = [DateTime]::UtcNow.AddSeconds(-1) }
"""


@needs_pwsh
def test_a_nas_off_is_asked_every_minute_without_waiting(tmp_path: Path) -> None:
    """One question a minute, given up at the next ticks; it answers: taken back."""
    steps = (
        _FAKE_NAS
        + """
$out = @($missed.Count, (_mh_nas_back $missed), $asked)
Due; $out += (_mh_nas_back $missed), (_mh_nas_back $missed), $asked
Late; $out += (_mh_nas_back $missed), (_mh_nas_back $missed), $asked
$connected = $true
$page = @{ text = '{"busy": true}' }
Due; $out += (_mh_nas_back $missed), (_mh_nas_back $missed)
$page = @{ text = '{"busy": false}' }
Due; $out += (_mh_nas_back $missed), (_mh_nas_back $missed)
$out += @(_mh_nas_missed $null).Count
"""
    )
    result = _run(tmp_path, steps)
    assert result["out"] == [
        *(1, False, 0),
        *(False, False, 1),
        *(False, False, 1),
        *(False, False),  # it answers, the page works: the next minute
        *(False, True),
        0,
    ]


_NAS_STUBS: Final = r"""
$answers = $false
$typed = 0
$global:MediaHygieneNas = $null
function _mh_nas_up($address) { return $script:answers }
function _mh_nas_credential { $script:typed++; return 'secret' }
function _mh_nas_volume { return 'made' }
"""


@needs_pwsh
def test_a_nas_off_asks_no_password_and_is_taken_back(tmp_path: Path) -> None:
    """Followed by the home page only, once its password was proven in this window."""
    steps = (
        _NAS_STUBS
        + """
$out = @((_mh_nas_mount 'home').off.Count, $typed)
$global:MediaHygieneDetach = 'cid'
$out += (_mh_nas_mount 'home').off.Count
$answers = $true
$out += (_mh_nas_mount 'home').shares.Count, $typed
$answers = $false
$out += (_mh_nas_mount 'home').off.Count
$global:MediaHygieneDetach = $null
$out += (_mh_nas_mount 'audit').off.Count, $typed
"""
    )
    result = _run(tmp_path, steps, "function global:_mh_nas_file")
    assert result["out"] == [0, 0, 0, 1, 1, 1, 0, 1]


@needs_pwsh
def test_only_this_user_s_live_home_page_is_reused(tmp_path: Path) -> None:
    """Its id, its live console, its answer: any of them missing, a page of its own."""
    steps = f"""
$out = @(_mh_page_open '/x')
Say-File '{WATCH.cid}' '0123456789abcdef'
$since = '20270101'
$out += _mh_page_open '/x'
$users = @('media-hygiene.page=powershell-4242-20260101,a=b')
$out += _mh_page_open '/x'
$users = @("media-hygiene.page=powershell-$PID-20270101")
$out += _mh_page_open '/x'
$users = @('media-hygiene.page=powershell-4242-20270101')
$answer = $page; $page = $null
$out += _mh_page_open '/x'
$page = $answer
$out += _mh_page_open '/library/'
"""
    result = _run(tmp_path, steps)
    assert result["out"] == [False, False, False, False, False, True]
    ran = result["ran"]
    assert isinstance(ran, list)
    opened = [line for line in ran if line.startswith("open")]
    assert opened == ["open http://127.0.0.1:8088/library/"]
    assert "--filter id=0123456789abcdef --filter publish=8088" in str(ran)


def test_the_script_follows_what_comes_and_goes(tmp_path: Path) -> None:
    """The home server's window: the NAS off, the stick taken out, no compiled code."""
    script = _script(tmp_path)
    new = script[script.index(_START) : script.index("function global:_mh_eject_asked")]
    assert "Add-Type" not in new
    assert "InvokeVerb" not in script
    watch = script[script.index("function global:_mh_watch") :]
    watch = watch[: watch.index("\nfunction ", 10)]
    assert "_mh_nas_back $missed" in watch
    assert "_mh_out_tick" in watch
    assert watch.index("docker stop $id") < watch.index("_mh_eject_end $out")
    assert f"_mh_page_says '{EJECT_PATH}'" in script
    assert f"'library' {{ '{SEARCH_PAGE_PATH}' }}" in script
    main = script[: script.index("function global:_mh_browse(")]
    assert main.index("_mh_page_open $there") < main.index("(_mh_page_free)")
    # The stick's own quarantine is mounted, and made, only while the stick is there.
    assert '(_mh_there "E:\\")) { \'-v\'; "E:\\media-hygiene\\quarantine:' in main
    assert "_mh_there ([IO.Path]::GetPathRoot($folder))" in main


_FAKE_DOCKER: Final = """
docker() {
    echo "docker $*" >> "$HOME/ran"
    if [[ "$*" == "ps --filter id="* ]]; then cat "$HOME/labels" 2>/dev/null; fi
    return 0
}
"""


@pytest.mark.parametrize("live", [True, False])
def test_bash_opens_the_page_of_another_terminal(tmp_path: Path, *, live: bool) -> None:
    """`mh library` beside a live home page: its tab; a dead one: a page of its own."""
    code = bash_mh(tmp_path, _COMMANDS, _FAKE_DOCKER)
    home = tmp_path / "home"
    reports = home / "media-hygiene" / "reports"
    reports.mkdir(parents=True)
    (reports / WATCH.cid).write_text("0123456789abcdef\n")
    fake_program(tmp_path / "bin", "xdg-open", 'echo "open $1" >> "$HOME/ran"')
    owner = "sleep 30 & other=$!\n"
    since = '$(_mh_started "$other")' if live else "1"
    label = f'echo "media-hygiene.page=bash-$other-{since}" > "$HOME/labels"\n'
    path = f"{tmp_path / 'bin'}:/usr/bin:/bin"
    line = f"{code}\n{owner}{label}mh library\nstatus=$?\nkill $other\nexit $status"
    done = run_bash(line, {"HOME": str(home), "PATH": path})
    ran = (home / "ran").read_text()
    opened = f"open http://127.0.0.1:8088{SEARCH_PAGE_PATH}\n"
    assert done.returncode == 0, done.stderr
    assert (opened in ran) is live
    assert ("docker run" in ran) is not live
    assert ("already open" in done.stderr) is live


def test_bash_leaves_eject_to_windows(tmp_path: Path) -> None:
    """WSL shares no stick with Docker Desktop: said, nothing run."""
    code = bash_mh(tmp_path, _COMMANDS, _FAKE_DOCKER)
    done = run_bash(f"{code}\nmh eject E:", {"HOME": str(tmp_path), "PATH": "/bin"})
    assert done.returncode != 0
    assert "mh eject is for Windows only" in done.stderr

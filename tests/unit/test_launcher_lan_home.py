"""`mh --lan` opens by itself at home only, and on a VPN when asked (0685).

The rules run for real in PowerShell, Windows' network commands replaced by the test's
own; where `pwsh` is not installed (the devcontainer), its text only is checked.
"""

from __future__ import annotations

import json
import re
import shutil
import subprocess
from dataclasses import replace
from typing import TYPE_CHECKING, Final

import pytest

from media_hygiene.paths.docker_run import Shell
from media_hygiene.paths.mounts import MountTable
from media_hygiene.services.launcher import (
    LauncherCommands,
    launcher_script,
    render_script,
)
from media_hygiene.services.launcher_lan import PRIVATE_IPV4, VPN_IPV4, lan_command
from tests.support.runtime import make_locations, make_runtime

if TYPE_CHECKING:
    from pathlib import Path

_COMMANDS: Final = LauncherCommands(("audit", "home"), (), ("home",), (), 8088)
_START: Final = "function global:_mh_lan {"
_HOME: Final = "A0-B1-C2-D3-E4-F5"
_HOTEL: Final = "10-20-30-40-50-60"
_needs_pwsh = pytest.mark.skipif(
    shutil.which("pwsh") is None, reason="PowerShell is not installed"
)
# Windows' commands, and what `mh` itself brings, played by the test. The network is in
# `$net`: its address, its router, its category; `$tunnel` the adapters of a VPN.
_STUBS: Final = r"""
$said = New-Object Collections.ArrayList
function Write-Host($text) { $null = $said.Add("$text") }
function _mh_page_free { return $true }
function _mh_home { $script:opened = @(_mh_lan_page 'home') }
function _mh_ask($question) { return $script:answer }
function _mh_lan_file { return $script:file }
function Test-Connection { return $true }
function Get-NetIPConfiguration {
    if (-not $net) { return }
    $gateway = [pscustomobject]@{ NextHop = '192.168.1.1' }
    [pscustomobject]@{ IPv4DefaultGateway = @($gateway)
        NetAdapter = [pscustomobject]@{ Status = 'Up' }; InterfaceIndex = 7
        IPv4Address = @([pscustomobject]@{ IPAddress = $net.address }) }
}
function Get-NetNeighbor {
    if (-not $net.router) { return }
    [pscustomobject]@{ State = 'Reachable'; LinkLayerAddress = $net.router }
}
function Get-NetConnectionProfile {
    [pscustomobject]@{ NetworkCategory = $net.category }
}
function Get-NetAdapter { return $tunnel }
function Get-NetIPAddress($InterfaceIndex) {
    $tunnel | Where-Object { $_.InterfaceIndex -eq $InterfaceIndex }
}
function Net($address, $router, $category = 'Private') {
    $script:net = @{ address = $address; router = $router; category = $category }
}
function Vpn($address, $description) {
    $script:tunnel = @([pscustomobject]@{ Status = 'Up'; InterfaceIndex = 9
        InterfaceDescription = $description; IPAddress = $address })
}
$file = Join-Path ([IO.Path]::GetTempPath()) ([Guid]::NewGuid().ToString()) 'home.txt'
"""
_RESULT: Final = r"""
$kept = @()
if (Test-Path -LiteralPath $file) { $kept = @([IO.File]::ReadAllLines($file)) }
@{ said = @($said); lan = $global:MediaHygieneLan; kept = @($kept); opened = @($opened)
   out = @($out) } | ConvertTo-Json -Depth 4
$folder = Split-Path -Parent $file
if (Test-Path -LiteralPath $folder) { Remove-Item -LiteralPath $folder -Recurse }
"""


def _script(tmp_path: Path) -> str:
    runtime = replace(
        make_runtime(make_locations(tmp_path)), mounts=MountTable(frozenset())
    )
    return render_script(launcher_script(runtime, Shell.POWERSHELL, _COMMANDS))


def _run(tmp_path: Path, steps: str) -> dict[str, object]:
    """Run steps on the rendered functions of `mh --lan`, then read what they left."""
    script = _script(tmp_path)
    program = "\n".join((script[script.index(_START) :], _STUBS, steps, _RESULT))
    tool = shutil.which("pwsh")
    assert tool is not None
    read = "Invoke-Expression ([Console]::In.ReadToEnd())"
    done = subprocess.run(  # noqa: S603  # the script under test, on stubs only
        (tool, "-NoProfile", "-Command", read),
        input=program,
        capture_output=True,
        text=True,
        check=False,
        timeout=120,
    )
    assert not done.stderr, done.stderr
    found: dict[str, object] = json.loads(done.stdout)
    return found


def _lan(result: dict[str, object]) -> dict[str, object]:
    lan = result["lan"]
    assert isinstance(lan, dict)
    return lan


@_needs_pwsh
def test_the_first_private_network_is_remembered_then_opens_by_itself(
    tmp_path: Path,
) -> None:
    """The first time: kept in the file; the next launch opens without a question."""
    steps = f"""
Net '192.168.1.20' '{_HOME}'
$out = @(_mh_lan_open $true)
$out += _mh_lan_open $true
"""
    result = _run(tmp_path, steps)
    lan = _lan(result)
    assert result["out"] == [True, True]
    assert result["kept"] == [_HOME.replace("-", "")]  # once
    assert (lan["address"], lan["away"]) == ("192.168.1.20", "")
    assert _HOME.replace("-", "") not in str(result["said"])


@_needs_pwsh
@pytest.mark.parametrize(
    "elsewhere",
    [
        f"Net '192.168.1.20' '{_HOTEL}'",  # the same address, another router
        "Net '192.168.1.20' ''",  # its router cannot be read
        f"Net '10.0.0.9' '{_HOTEL}' 'Public'",
    ],
)
def test_another_network_publishes_nothing_until_answered(
    tmp_path: Path, elsewhere: str
) -> None:
    """The page on this PC, its card asking; the network is not remembered."""
    steps = f"""
Net '192.168.1.20' '{_HOME}'
$null = _mh_lan_open $true
{elsewhere}
$out = _mh_lan_open $true
$opened = @(_mh_lan_page 'home')
"""
    result = _run(tmp_path, steps)
    assert _lan(result)["problem"] == "other"
    assert "address" not in _lan(result)
    assert result["opened"] == ["-e", "MEDIA_HYGIENE_LAUNCHER_LAN_PROBLEM=other"]
    assert result["kept"] == [_HOME.replace("-", "")]


@_needs_pwsh
def test_a_first_network_windows_calls_public_is_asked_not_remembered(
    tmp_path: Path,
) -> None:
    """A hotel seen before home must not become home."""
    result = _run(
        tmp_path, f"Net '10.0.0.9' '{_HOTEL}' 'Public'\n$out = _mh_lan_open $true"
    )
    assert _lan(result)["problem"] == "other"
    assert result["kept"] == []


@_needs_pwsh
@pytest.mark.parametrize(
    ("code", "expected"), [(8, ("new", 1)), (9, ("paired", 1)), (10, ("", 2))]
)
def test_the_card_s_answer_opens_the_network(
    tmp_path: Path, code: int, expected: tuple[str, int]
) -> None:
    """For this session, with the devices of home or not; or home from now on."""
    away, count = expected
    steps = f"""
Net '192.168.1.20' '{_HOME}'
$null = _mh_lan_open $true
Net '10.0.0.9' '{_HOTEL}'
$null = _mh_lan_open $true
_mh_lan_answer {code}
$opened = @(_mh_lan_page 'home')
"""
    result = _run(tmp_path, steps)
    lan, kept, opened = _lan(result), result["kept"], result["opened"]
    assert isinstance(kept, list)
    assert isinstance(opened, list)
    assert (lan["address"], lan["away"]) == ("10.0.0.9", away)
    assert len(kept) == count
    assert "10.0.0.9:8088:48088" in opened
    said = f"MEDIA_HYGIENE_LAUNCHER_LAN_AWAY={away}"
    assert (said in opened) is bool(away)
    assert not any(_HOTEL.replace("-", "") in str(word) for word in opened)


@_needs_pwsh
def test_an_unreadable_file_makes_no_network_home(tmp_path: Path) -> None:
    """Asked, never remembered over it (a folder at its place: every read fails)."""
    steps = f"""
$null = New-Item -ItemType Directory -Force -Path $file
Net '10.0.0.9' '{_HOTEL}'
$out = _mh_lan_open $true
Remove-Item -LiteralPath $file
"""
    result = _run(tmp_path, steps)
    assert _lan(result)["problem"] == "other"
    assert result["kept"] == []


@_needs_pwsh
def test_an_answer_about_another_network_opens_nothing(tmp_path: Path) -> None:
    """The PC moved between the question and the answer: asked again."""
    steps = f"""
Net '192.168.1.20' '{_HOME}'
$null = _mh_lan_open $true
Net '10.0.0.9' '{_HOTEL}'
$null = _mh_lan_open $true
Net '10.0.0.9' '66-66-66-66-66-66'
_mh_lan_answer 10
"""
    result = _run(tmp_path, steps)
    assert _lan(result)["problem"] == "other"
    assert result["kept"] == [_HOME.replace("-", "")]


@_needs_pwsh
@pytest.mark.parametrize(("answer", "opens"), [("n", False), ("", False), ("o", True)])
def test_the_slideshow_asks_in_the_console(
    tmp_path: Path, answer: str, *, opens: bool
) -> None:
    """`mh slideshow --lan` has no card: No is the default."""
    steps = f"""
Net '192.168.1.20' '{_HOME}'
$null = _mh_lan_open $true
$global:MediaHygieneLan = $null
Net '10.0.0.9' '{_HOTEL}'
$answer = '{answer}'
$out = _mh_lan_open
"""
    result = _run(tmp_path, steps)
    assert result["out"] == [opens]
    if opens:
        assert _lan(result)["away"] == "new"
    else:
        assert result["lan"] is None


@_needs_pwsh
@pytest.mark.parametrize(
    ("adapter", "taken"),
    [
        ("Vpn '100.101.102.103' 'Tailscale Tunnel'", "100.101.102.103"),
        ("Vpn '10.8.0.2' 'WireGuard Tunnel'", "10.8.0.2"),
        ("Vpn '100.101.102.103' 'Mobile Broadband Adapter'", None),  # an operator's
        ("Vpn '100.128.0.1' 'Tailscale Tunnel'", None),
        ("Vpn '8.8.8.8' 'WireGuard Tunnel'", None),  # public: refused in every case
    ],
)
def test_the_vpn_opens_for_one_launch_only(
    tmp_path: Path, adapter: str, taken: str | None
) -> None:
    """`--vpn`: the VPN's address, nothing left after; without it, never taken."""
    steps = f"""
$net = $null
{adapter}
_mh_lan_vpn
$out = @($null -eq $global:MediaHygieneLan)
$null = _mh_lan_open $true
"""
    result = _run(tmp_path, steps)
    opened = result["opened"]
    assert isinstance(opened, list)
    assert result["out"] == [True]
    assert _lan(result)["problem"] == "none"  # the next launch: refused again
    assert result["kept"] == []
    if taken is None:
        assert opened == ["-e", "MEDIA_HYGIENE_LAUNCHER_LAN_PROBLEM=vpn"]
    else:
        assert f"{taken}:8088:48088" in opened
        assert "MEDIA_HYGIENE_LAUNCHER_LAN_VPN=1" in opened


@_needs_pwsh
def test_an_operator_s_address_is_refused_without_the_option(tmp_path: Path) -> None:
    """100.64.0.0/10 on the adapter reaching the router: a mobile operator's."""
    result = _run(tmp_path, f"Net '100.64.0.7' '{_HOME}'\n$out = _mh_lan_open $true")
    assert _lan(result) == {"problem": "none"}


@pytest.mark.parametrize(
    ("address", "home", "vpn"),
    [
        ("192.168.1.20", True, False),
        ("100.64.0.1", False, True),
        ("100.127.255.254", False, True),
        ("100.63.0.1", False, False),
        ("100.128.0.1", False, False),
        ("8.8.8.8", False, False),
    ],
)
def test_the_ranges_of_the_script(address: str, *, home: bool, vpn: bool) -> None:
    """RFC 1918 for a home, RFC 6598 for a VPN; a public address in neither."""
    assert bool(re.match(PRIVATE_IPV4, address)) is home
    assert bool(re.match(VPN_IPV4, address)) is vpn


def test_the_router_is_never_shown_nor_given_to_a_container(tmp_path: Path) -> None:
    """It is in no message and no `docker run` option; its file is in no mount."""
    script = _script(tmp_path)
    file = lan_command().home_file
    assert file == r"$HOME\media-hygiene\home-network.txt"
    assert script.count(file) == 1  # the function that names it: never mounted
    lan = script[script.index(_START) :]
    assert not re.search(r'Write-Host "[^"]*\$\S*router', lan)
    options = lan[lan.index("function global:_mh_lan_page") :]
    assert "router" not in options


def test_the_vpn_is_an_option_of_one_launch(tmp_path: Path) -> None:
    """Typed with `--lan`; the loop's state is cleared, nothing is written."""
    script = _script(tmp_path)
    assert "$rest -contains '--lan' -and $rest -contains '--vpn'" in script
    block = script[script.index("function global:_mh_lan_vpn {") :]
    block = block[: block.index("\n}")]
    assert "finally { $global:MediaHygieneLan = $null }" in block
    home = script[script.index("function global:_mh_home {") :]
    assert "if ($status -ge 8 -and $status -le 10) {" in home

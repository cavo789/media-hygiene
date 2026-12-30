"""`mh` runs its containers with the least privilege (0686)."""

from __future__ import annotations

import re
from dataclasses import replace
from typing import TYPE_CHECKING, Final

import pytest
import typer

from media_hygiene.cli.app import build_app
from media_hygiene.cli.network import NEEDS_NETWORK, OFFLINE_OPTIONS, ONLINE_OPTIONS
from media_hygiene.cli.safety import PAGE_COMMANDS
from media_hygiene.paths.docker_run import (
    LEAST_PRIVILEGE,
    ROOT_RIGHTS,
    DockerRun,
    Shell,
)
from media_hygiene.paths.mounts import MountTable
from media_hygiene.services.launcher import (
    LauncherCommands,
    launcher_script,
    render_script,
)
from media_hygiene.services.launcher_privilege import PrivilegeOptions
from tests.support.host_bash import bash_mh, run_bash
from tests.support.runtime import make_locations, make_runtime

if TYPE_CHECKING:
    from pathlib import Path

_OFFLINE: Final = "--network none"
_COMMANDS: Final = LauncherCommands(
    names=tuple(NEEDS_NETWORK),
    writers=("clean",),
    pages=tuple(sorted(PAGE_COMMANDS)),
    data=("menu",),
    port=8088,
    offline=tuple(name for name, needs in NEEDS_NETWORK.items() if not needs),
    online_options=ONLINE_OPTIONS,
    offline_options=OFFLINE_OPTIONS,
)


def _script(tmp_path: Path, shell: Shell) -> str:
    """The launcher of a shell, every command known."""
    runtime = make_runtime(make_locations(tmp_path))
    bare = replace(runtime, mounts=MountTable(frozenset()))
    return render_script(launcher_script(bare, shell, _COMMANDS))


def _ran(tmp_path: Path, line: str) -> str:
    """The `docker run` the bash `mh` types for a command."""
    fake = 'docker() { if [[ "$1" == run ]]; then echo "ran: $*"; fi; }'
    quiet = "_mh_browse() { :; }; _mh_home() { :; }"
    code = f"{bash_mh(tmp_path, _COMMANDS, fake)}; {quiet}; {line}"
    done = run_bash(code, {"HOME": str(tmp_path), "PATH": "/usr/bin:/bin"})
    found = [text for text in done.stdout.splitlines() if text.startswith("ran: ")]
    assert len(found) == 1, done.stderr
    return found[0]


def test_every_command_says_whether_it_needs_the_network() -> None:
    """A new command without its line fails here."""
    group = typer.main.get_command(build_app())
    assert set(NEEDS_NETWORK) == set(getattr(group, "commands", {}))


def test_the_commands_reading_every_photo_need_none() -> None:
    """The decoders run without a way out: the audit first."""
    readers = ("audit", "clean", "sort", "undo", "purge", "inventory", "backup")
    assert not any(NEEDS_NETWORK[name] for name in readers)


@pytest.mark.parametrize("name", sorted(NEEDS_NETWORK))
def test_bash_gives_no_network_to_the_others(tmp_path: Path, name: str) -> None:
    """Each command as typed: none, unless it serves its page or calls a service."""
    if name in {"push", "pull"}:
        pytest.skip("run by Windows itself")
    ran = _ran(tmp_path, f"mh --color never {name}")
    assert LEAST_PRIVILEGE in ran
    assert "--pids-limit" in ran
    assert (_OFFLINE in ran) == (not NEEDS_NETWORK[name] and name not in PAGE_COMMANDS)
    assert not (_OFFLINE in ran and " -p " in ran)


@pytest.mark.parametrize(
    ("line", "offline"),
    [
        ("mh audit --people", False),  # its models, downloaded once
        ("mh classify --no-describe", True),
        ("_mh_step=s1 mh undo last --yes", True),  # from the home page: no page (0586)
        ("mh import --pick", False),
    ],
)
def test_an_option_may_change_it(tmp_path: Path, line: str, offline: bool) -> None:  # noqa: FBT001
    """The same command, with or without a service."""
    assert (_OFFLINE in _ran(tmp_path, line)) == offline


@pytest.mark.parametrize("shell", list(Shell))
def test_every_docker_run_of_the_script_drops_its_privileges(
    tmp_path: Path, shell: Shell
) -> None:
    """The home page's, the phone's, the push's, `mh update`'s: none forgotten."""
    text = _script(tmp_path, shell).replace("`\n", " ").replace("\\\n", " ")
    code = "\n".join(
        line for line in text.splitlines() if not line.lstrip().startswith("#")
    )
    runs = [
        line[found.start() :]
        for line in code.splitlines()
        for found in re.finditer(r"docker run --rm", line)
    ]
    assert runs
    base = PrivilegeOptions().base
    assert [run[:200] for run in runs if base not in " ".join(run.split())] == []


def test_powershell_decides_the_same_way(tmp_path: Path) -> None:
    """mh.ps1 holds the same lists; a page always keeps the network."""
    text = _script(tmp_path, Shell.POWERSHELL)
    decided = next(line for line in text.splitlines() if "$offline = $command" in line)
    assert "'audit'" in decided
    assert "'tags'" not in decided
    assert "'--no-describe'" in decided
    assert "if ($page -or @($rest | Where-Object { $_ -in @('--people') })" in text
    assert "$network = @(if ($offline) { '--network', 'none' })" in text
    # The steps of a push and a pull never need it, a phone's only for its page.
    assert text.count("--network none @($run.marks)") == 1
    assert "@(if (-not $page) { '--network', 'none' }) @page" in text


def test_root_keeps_the_rights_it_writes_with(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A WSL without a user: root alone cannot write in the cache without them."""
    text = _script(tmp_path, Shell.BASH)
    assert f'if [[ "$EUID" -eq 0 ]]; then rights+=({ROOT_RIGHTS}); fi' in text
    assert ROOT_RIGHTS not in _script(tmp_path, Shell.POWERSHELL)
    typed = DockerRun((), (), "audit")
    monkeypatch.setattr("os.getuid", lambda: 1000)
    assert ROOT_RIGHTS not in typed.render(Shell.BASH)
    monkeypatch.setattr("os.getuid", lambda: 0)
    assert ROOT_RIGHTS in typed.render(Shell.BASH)
    assert ROOT_RIGHTS not in typed.render(Shell.POWERSHELL)

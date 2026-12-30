"""`mh pull` in the launchers (0436), checked as text: there is no PowerShell here.

The rendered `mh.ps1` never mirrors, purges nor replaces, mounts the photos and the
backup read-only, asks once, journals before it copies and proves before it places; a
drive gone is named with the command to type. The bash `mh` refuses it.
"""

from __future__ import annotations

from typing import TYPE_CHECKING, Final

import pytest

from media_hygiene.constants import Locale
from media_hygiene.i18n import using
from media_hygiene.scan.skipped_dirs import PULL_STAGE
from media_hygiene.services.launcher import (
    LauncherCommands,
    launcher_script,
    render_script,
)
from media_hygiene.services.launcher_pull import EXAMPLE, ROBOCOPY_BACK
from media_hygiene.services.pull_lines import PULL_STEP, PullOrder, PullStep
from tests.support.host_bash import bash_mh, run_bash
from tests.unit.test_launcher_ascii import accented_runtime, expanded

if TYPE_CHECKING:
    from pathlib import Path

_COMMANDS: Final = LauncherCommands(("audit", "menu"), (), (), ("menu",), 8088)
_FUNCTIONS: Final = (
    "pull",
    "pull_run",
    "pull_data",
    "pull_inside",
    "pull_copy",
    "pull_place",
)


def _script(locale: Locale = Locale.EN) -> str:
    """The rendered `mh.ps1`, checked ASCII, as PowerShell evaluates its strings."""
    with using(locale):
        text = render_script(launcher_script(accented_runtime(), None, _COMMANDS))
    assert text.isascii()
    return expanded(text)


def _body(text: str, name: str) -> str:
    """One function of the script, which defines it once."""
    lines = [
        at for end in "( " if (at := text.find(f"function global:_mh_{name}{end}")) >= 0
    ]
    assert len(lines) == 1, name
    return text[lines[0] : text.index("\n}\n", lines[0]) + 3]


def _code(body: str) -> str:
    """A function without its comments."""
    return "\n".join(
        line for line in body.splitlines() if not line.lstrip().startswith("#")
    )


def test_the_dispatcher_calls_it() -> None:
    """`mh pull` runs the host function."""
    assert "'pull' { _mh_pull @more; return }" in _script()


def test_nothing_on_the_pc_or_the_backup_is_ever_replaced() -> None:
    """No mirror, no purge, no forced move; robocopy skips every file already there."""
    text = _script()
    whole = "".join(_body(text, name) for name in _FUNCTIONS)
    for word in ("/PURGE", "/MIR", "/MOV", " MOVE-ITEM", "COPY-ITEM"):
        assert word not in whole.upper(), word
    copy = _body(text, "pull_copy")
    for option in ("/XC", "/XN", "/XO", "/COPY:DAT"):
        assert option in ROBOCOPY_BACK
        assert f"'{option}'" in copy
    assert ", $false)" in copy  # File.Copy, no overwrite
    assert "[IO.File]::Move($from, $file)" in _body(text, "pull_place")


@pytest.mark.parametrize("name", _FUNCTIONS)
def test_only_the_waiting_folder_is_ever_erased(name: str) -> None:
    """Each `Remove-Item` names a waiting copy, never a photo nor the backup."""
    for line in _code(_body(_script(), name)).splitlines():
        if "Remove-Item" in line:
            assert (
                "$waiting" in line
                or "$cut.FullName" in line
                or "DROP" in line
                or (f"'{PullOrder.DROP.value}'" in line)
            ), line


def test_everything_is_mounted_read_only() -> None:
    """The photos `:ro`; the backup never created (`-existing`)."""
    text = _script()
    assert ':${point}:ro"' in _body(text, "pull_data")
    main = _body(text, "pull")
    assert "_mh_push_mount $to -existing" in main
    assert f"step = '{PULL_STEP}'" in main
    assert "if (-not $existing) { $null = New-Item" in _body(text, "push_mount")


def test_the_steps_run_in_order_and_ask_once() -> None:
    """Drives checked, plan, question, journal, copies, proof, renames, closing."""
    run = _body(_script(), "pull_run")
    order = [
        run.index(f"'{PullStep.FOLDERS.value}'"),
        run.index("$gone.Count -gt 0"),
        run.index(f"'{PullStep.PLAN.value}'"),
        run.index("(_mh_ask "),
        run.index(f"'{PullStep.START.value}'"),
        run.index("_mh_pull_copy $copies"),
        run.index(f"'{PullStep.PROVE.value}'"),
        run.index("_mh_pull_place $fields[1]"),
        run.index(f"'{PullStep.DONE.value}'"),
        run.index("Remove-Item -LiteralPath $waiting"),
    ]
    assert order == sorted(order)
    assert run.count("(_mh_ask ") == 1


def test_a_drive_gone_is_named_with_the_command_to_type() -> None:
    r"""The letter, then `mh pull --from … --folder "D/Photos=E:\Photos"`."""
    run = _body(_script(), "pull_run")
    assert "This PC has no drive ${letter}: any more" in run
    assert 'mh pull --from `"$($run.target)`" $typed' in run
    assert f"'{PULL_STAGE}'" in run


def test_the_messages_are_french_in_french() -> None:
    """Translated, still ASCII in the file."""
    assert "Les recopier" in _body(_script(Locale.FR), "pull_run")


def test_bash_refuses_it_and_says_what_to_type(tmp_path: Path) -> None:
    """Why, the command to paste in Windows PowerShell, status 2; no docker call."""
    loaded = bash_mh(tmp_path, _COMMANDS, "")
    env = {"HOME": str(tmp_path), "PATH": "/usr/bin:/bin"}
    done = run_bash(f"{loaded}; mh pull; echo status=$?", env)
    assert "mh pull is for Windows only" in done.stderr
    assert "Windows PowerShell" in done.stderr
    assert done.stderr.endswith(f"    {EXAMPLE}\n")
    assert done.stdout == "status=2\n"

"""`mh import --phone --free`, round after round (0729), run in PowerShell.

The functions of the rendered `mh.ps1`, on a phone played by a folder: `Namespace`,
`Items`, `CopyHere` and `MoveHere` do on files what `Shell.Application` does over USB.
The page is a list of answers, the container a few lines that compare real SHA-256.
What stays on the phone, and on the PC, is read from the disk after each session.
"""

from __future__ import annotations

from pathlib import Path
from typing import TYPE_CHECKING, Final, cast

from media_hygiene.constants import Locale
from media_hygiene.i18n import using
from media_hygiene.services.launcher import (
    LauncherCommands,
    launcher_script,
    render_script,
)
from media_hygiene.services.launcher_phone import STALL_SECONDS
from tests.support.powershell import needs_pwsh, run_powershell
from tests.unit.test_launcher_ascii import accented_runtime

if TYPE_CHECKING:
    from collections.abc import Sequence

_COMMANDS: Final = LauncherCommands(("audit", "menu"), (), (), ("menu",), 8088)
# The functions of the loop, `_mh_phone_<name>`; the others are played by the stage.
_FUNCTIONS: Final = [
    "list",
    "there",
    "files",
    "name",
    "size",
    "date",
    "wait",
    "clear",
    "offered",
    "round",
    "freed",
    "stage",
    "move",
    "gone",
]
_STAGE: Final = Path("tests/support/phone_rounds_stage.ps1").read_text("ascii")
_RUN: Final = Path("tests/support/phone_rounds_run.ps1").read_text("ascii")


def _functions() -> str:
    """The functions of the freeing loop, whole, a stalled copy given up after 1 s."""
    with using(Locale.EN):
        text = render_script(launcher_script(accented_runtime(), None, _COMMANDS))
    found = []
    for name in _FUNCTIONS:
        start = text.index(f"function global:_mh_phone_{name}(")
        found.append(text[start : text.index("\n}\n", start) + 3])
    stall = f"TotalSeconds -lt {STALL_SECONDS})"
    code = "\n".join(found)
    assert stall in code
    return code.replace(stall, "TotalSeconds -lt 1)")


def _session(answers: Sequence[str], steps: str = "") -> dict[str, list[str]]:
    """Free the phone, the page answering these, one per round."""
    given = ", ".join(answers)
    program = f"{_functions()}\n{_STAGE}\n$answers = @({given})\n{steps}\n{_RUN}"
    return cast("dict[str, list[str]]", run_powershell(program))


def _said(session: dict[str, list[str]], text: str) -> bool:
    return any(text in line for line in session["said"])


@needs_pwsh
def test_the_page_comes_back_with_what_is_left_until_done() -> None:
    """Two rounds, then Done: each page holds what the phone still lists, no more."""
    done = _session(["'a'", "'b,d'", "''"])
    assert done["pages"] == [
        "again=False run= a.jpg,b.jpg,c.jpg,d.jpg,f.jpg",
        "again=True run=20260301-120000 b.jpg,c.jpg,d.jpg,f.jpg",
        "again=True run=20260301-120000 c.jpg,d.jpg,f.jpg",
    ]
    assert done["phone"] == ["c", "d", "e", "f"]  # d differs, e is not on the PC
    assert done["pc"] == []  # no moved copy left
    assert done["folders"] == []
    assert _said(done, "2 files deleted")  # the whole session, once
    assert _said(done, "Kept on the phone, the PC not holding their content: 1.")
    assert _said(done, "Set aside before, left on the phone: 1.")
    plans = [line for line in done["ran"] if line.startswith("phone-plan")]
    # The phone listed again after each round: 6 files, then 5, then 4.
    assert [line.rsplit(" ", 1)[1] for line in plans] == ["6", "5", "4"]


@needs_pwsh
def test_done_at_once_deletes_nothing() -> None:
    """No file ticked on the first page: nothing copied, proven nor moved."""
    left = _session(["''"])
    assert left["phone"] == ["a", "b", "c", "d", "e", "f"]
    assert len(left["pages"]) == 1
    assert not any("phone-prove" in line for line in left["ran"])
    assert left["said"][-1] == "Nothing was deleted from the phone."


@needs_pwsh
def test_a_round_that_proves_nothing_starts_the_next_one_without_a_run() -> None:
    """Every ticked file differs: no run to go on with, then a new one."""
    done = _session(["'d'", "'a'", "''"])
    assert done["pages"][1].startswith("again=True run= ")
    assert done["pages"][2].startswith("again=True run=20260301-120000 ")
    assert done["phone"] == ["b", "c", "d", "e", "f"]


@needs_pwsh
def test_a_file_the_page_did_not_show_is_never_touched() -> None:
    """A line of another file (new on the phone, or invented): ignored."""
    forged = (
        '{ return ,@("library`tCamera/e.jpg`t7`t`tx", "library`tCamera/z.jpg`t7`t`tx",'
        ' "library`tCamera/a.jpg`t7`t`tx") }'
    )
    done = _session([forged, "''"])
    assert done["phone"] == ["b", "c", "d", "e", "f"]


@needs_pwsh
def test_an_unplugged_phone_stops_the_loop_with_nothing_lost() -> None:
    """The cable pulled at the second move: said, no page again, no photo lost."""
    pulled = (
        "$moves = 0\n$onMove = { param($item, $to) $script:moves++; "
        "if ($script:moves -eq 2) { $script:plugged = $false; return }; "
        "Move-Item -LiteralPath $item.Path -Destination $to }"
    )
    done = _session(["'a,b,c'"], pulled)
    assert len(done["pages"]) == 1
    assert done["phone"] == ["b", "c", "d", "e", "f"]
    assert _said(done, "1 files deleted")
    assert _said(done, "The phone no longer answers")
    # What was seen gone is journaled, although the round stopped.
    assert any(line.startswith("phone-done") for line in done["ran"])


@needs_pwsh
def test_a_phone_locked_after_the_copy_is_not_said_freed() -> None:
    """Locked, it lists nothing: never read as gone; the moved copy is kept, said."""
    locks = (
        "$onMove = { param($item, $to) Copy-Item -LiteralPath $item.Path "
        "-Destination $to; $script:locked = $true }"
    )
    done = _session(["'a,b'"], locks)
    assert done["phone"] == ["a", "b", "c", "d", "e", "f"]
    assert done["pc"] == ["a.jpg"]
    assert not any(line.startswith("phone-done") for line in done["ran"])
    assert _said(done, "0 files deleted")
    assert _said(done, "A copy moved off the phone is kept in")
    assert _said(done, "The phone no longer answers")


@needs_pwsh
def test_a_phone_locked_before_it_is_listed_again_ends_the_loop() -> None:
    """The new listing would be empty: not taken for a phone with nothing left."""
    locks = (
        "$plain = ${function:_mh_phone_docker}\n"
        "function _mh_phone_docker($lines, [string]$to, $page, $words) {\n"
        "    $out = & $script:plain $lines $to $page $words\n"
        "    if ($words[0] -eq 'phone-done') { $script:locked = $true }\n"
        "    return ,$out\n}"
    )
    done = _session(["'a'"], locks)
    assert len(done["pages"]) == 1
    assert _said(done, "1 files deleted")
    assert _said(done, "The phone no longer answers")
    assert not _said(done, "Nothing left on the phone")


@needs_pwsh
def test_a_copy_that_differs_after_the_move_is_kept_on_the_pc() -> None:
    """Off the phone with another content: the copy stays, its folder said."""
    altered = (
        "$onMove = { param($item, $to) "
        "[IO.File]::WriteAllText((Join-Path $to $item.Name), 'photo ?'); "
        "Remove-Item -LiteralPath $item.Path }"
    )
    done = _session(["'a'", "''"], altered)
    assert done["pc"] == ["a.jpg"]
    assert _said(done, "0 files deleted")
    assert _said(done, "with another content than the one proven: 1, kept in")


@needs_pwsh
def test_the_loop_ends_by_itself_once_nothing_is_left() -> None:
    """Every file offered deleted: no empty page, the counts said."""
    program = 'Remove-Item -LiteralPath "$camera/d.jpg", "$camera/f.jpg"'
    done = _session(["'a,b,c'"], program)
    assert len(done["pages"]) == 1
    assert done["phone"] == ["e"]
    assert _said(done, "Nothing left on the phone that the PC holds.")
    assert _said(done, "3 files deleted")


@needs_pwsh
def test_a_tab_closed_in_a_later_round_says_the_counts_and_ends_mh() -> None:
    """The home page's own tab closed (code 3): what was done said, the code kept."""
    done = _session(["'a'", "{ $global:LASTEXITCODE = 3; return $null }"])
    assert done["phone"] == ["b", "c", "d", "e", "f"]
    assert _said(done, "1 files deleted")
    assert cast("object", done["code"]) == 3

"""`mh` alone: the home page; a step chosen there runs here, then the page again.

TODO 0210. `home` ends with `STEP_EXIT_BASE + n` for step `n` (0209) only when the
launcher says it relays the steps: `-e MEDIA_HYGIENE_LAUNCHER_STEPS=1`, set by this loop
alone.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, replace
from pathlib import Path
from typing import TYPE_CHECKING, Final

import pytest

from media_hygiene.constants import ExitCode, Locale
from media_hygiene.i18n import using
from media_hygiene.paths.docker_run import Shell, Volume
from media_hygiene.paths.mounts import MountTable
from media_hygiene.review.going_home import TYPED_VARIABLE
from media_hygiene.review.home_fields import RELAY_FIELDS, write_step
from media_hygiene.review.home_views import (
    FIELDS_STEP,
    SIGNAL_EXIT_BASE,
    STEP_EXIT_BASE,
)
from media_hygiene.review.step_watch import WATCH
from media_hygiene.services.launcher import (
    LauncherCommands,
    launcher_script,
    render_script,
)
from media_hygiene.services.next_command import LAUNCHER_STEPS_VARIABLE
from media_hygiene.services.step_channel import QUIET_VARIABLE, STEP_VARIABLE
from tests.support.host_bash import run_bash
from tests.support.runtime import make_locations, make_runtime
from tests.unit.test_launcher_ascii import accented_runtime

if TYPE_CHECKING:
    import subprocess

_COMMANDS: Final = LauncherCommands(
    names=("audit", "browse", "clean", "history", "home", "menu", "review"),
    writers=("clean",),
    pages=("home", "browse", "review"),
    data=("menu",),
    port=8088,
)
# The reports are in a host folder: `mh` also reads the one-shot file of a form (0266).
_RELAY: Final = f"{LAUNCHER_STEPS_VARIABLE}={RELAY_FIELDS}"
# The home server kept up in the background, the steps run beside it (0355).
_KEPT: Final = f"{LAUNCHER_STEPS_VARIABLE}={WATCH.kept}"
# `menu` prints its steps; `home` exits with the next code of $CODES (then 0) and
# says whether it was told to relay; any other command says it ran.
_FAKE_DOCKER: Final = r"""
said() { echo "$1" >> "$HOME/said"; }  # what the fake image did, in order
docker() {
    if [[ "$1" == version ]]; then return 0; fi
    if [[ "$1" == stop ]]; then said "stopped:$2"; return 0; fi
    if [[ "$1" == wait ]]; then
        if [[ -s "$HOME/unplug" ]]; then
            # A folder removed during the session (0359): served until mh stops it.
            rm -rf -- "$(<"$HOME/unplug")" "$HOME/unplug"
            local waited
            for waited in $(seq 80); do
                if grep -qs '^stopped:' "$HOME/said"; then break; fi
                sleep 0.1
            done
            echo 143
            return 0
        fi
        # The page asks the console steps of $HOME/asks one by one (0355), each once
        # the last is done; then the server ends with the code `run -d` kept.
        local asked step=0 tries
        if [[ -s "$HOME/asks" ]]; then
            while IFS= read -r asked; do
                step=$((step + 1))
                # Half a file first when asked (0482): mh must wait for the whole.
                if [[ -e "$HOME/half" ]]; then : > "$MH_NOW"; sleep 0.6; fi
                # Written whole then renamed, as the server does (0482).
                # A line `quiet <step>`: a step run without the window (0586).
                local quiet=false
                if [[ "$asked" == "quiet "* ]]; then quiet=true; fi
                asked="${asked#quiet }"
                printf '{\n"id": "s%d",\n"quiet": %s,\n"words": [\n"%s"\n]\n}\n' \
                    "$step" "$quiet" "$asked" > "$MH_NOW.part"
                mv -f -- "$MH_NOW.part" "$MH_NOW"
                for tries in $(seq 50); do
                    if grep -qs "\"s$step\"" "$MH_DONE"; then break; fi
                    sleep 0.1
                done
            done < "$HOME/asks"
        fi
        sleep 0.2
        cat "$HOME/home-code"
        return 0
    fi
    if [[ " $* " == *" menu "* ]]; then
        echo menu >> "$HOME/menus"  # each `mh menu` container (0354)
        printf '0\taudit\n1\taudit\n2\tclean --tier near\n3\thistory\n'
        printf '4\tbrowse\n5\treview\n'
        printf '110\thistory\n'  # 20 + 110 = 130: Ctrl+C must never run it (0287)
        return 0
    fi
    if [[ " $* " == *" review "* ]]; then
        sleep 0.3  # a page serves a while: its tab, if any, is opened meanwhile
        if [[ " $* " == *" -e RELAY "* ]]; then
            said "review:relayed"
        else
            said "review:alone"
        fi
        return 0
    fi
    if [[ " $* " == *" browse "* ]]; then
        local ended=0
        if [[ -s "$HOME/browse" ]]; then read -r ended < "$HOME/browse"; fi
        if [[ " $* " == *" -e RELAY "* ]]; then
            said "browse:relayed"
        else
            said "browse:alone"
        fi
        return "$ended"
    fi
    if [[ " $* " == *" home "* ]]; then
        local code=0 rest arg prev=""
        if [[ -s "$HOME/codes" ]]; then
            read -r code rest < "$HOME/codes"
            printf '%s\n' "$rest" > "$HOME/codes"
        fi
        if [[ " $* " == *" -d "* ]]; then
            # In the background (0355): its id in --cidfile, its code for `docker wait`.
            for arg in "$@"; do
                if [[ "$prev" == --cidfile ]]; then echo "home1" > "$arg"; fi
                prev="$arg"
            done
            echo "${code:-0}" > "$HOME/home-code"
            echo "home1"
            if [[ " $* " == *" -e KEPT "* ]]; then said "home:relayed"; return 0; fi
            said "home:alone"
            return 0
        fi
        sleep 0.3  # a page serves a while: its tab, if any, is opened meanwhile
        if [[ " $* " == *" -e RELAY "* ]]; then
            said "home:relayed"
        else
            said "home:alone"
        fi
        return "${code:-0}"
    fi
    local words=() seen=""
    for arg in "$@"; do
        if [[ "$arg" == history || "$arg" == clean ]]; then said "ran:$arg"; fi
        if [[ "$arg" == undo ]]; then
            # What a quiet step gets: no terminal, no port, its id (0586).
            if [[ " $* " == *" -p "* || " $* " == *" -i"* ]]; then
                said "ran:undo:window"
            elif [[ " $* " == *" -e STEP=s1 "* ]]; then said "ran:undo:quiet"; fi
            echo "undone line"; echo "a warning" >&2
        fi
        if [[ "$arg" == album ]]; then seen=1; fi
        if [[ -n "$seen" ]]; then words+=("$arg"); fi
    done
    if [[ -n "$seen" ]]; then (IFS='|'; said "ran:${words[*]}"); fi
    local ended=0  # a step ends with the code of `ran` (Ctrl+C during it: 130)
    if [[ -s "$HOME/ran" ]]; then read -r ended < "$HOME/ran"; fi
    return "$ended"
}
"""


@dataclass(frozen=True, slots=True)
class Unplugged:
    """`home`'s codes, and the photo folders of the script (0359)."""

    codes: str
    data: tuple[Volume, ...]


def _bash(
    tmp_path: Path,
    line: str,
    codes: str | tuple[str, str] | Unplugged,
) -> subprocess.CompletedProcess[str]:
    """Load the bash `mh` and run `line`; `home` exits with `codes`, one by one.

    A pair: `home`'s codes, then `browse`'s (its *Apply now* ends on that code).
    """
    data: tuple[Volume, ...] = ()
    if isinstance(codes, Unplugged):
        data = codes.data
        codes = codes.codes
    codes, browse = codes if isinstance(codes, tuple) else (codes, "0")
    runtime = replace(
        make_runtime(make_locations(tmp_path)), mounts=MountTable(frozenset())
    )
    script = tmp_path / "mh.sh"
    built = launcher_script(runtime, Shell.BASH, _COMMANDS)
    script.write_text(render_script(replace(built, data=data or built.data)))
    (tmp_path / "codes").write_text(f"{codes}\n")
    (tmp_path / "browse").write_text(f"{browse}\n")
    fake = (
        _FAKE_DOCKER.replace("RELAY", _RELAY)
        .replace("KEPT", _KEPT)
        .replace("STEP=", f"{STEP_VARIABLE}=")
    )
    # Each tab mh opens is one line of `tabs` (0280), instead of a browser.
    tab = '_mh_browse() { echo tab >> "$HOME/tabs"; }'
    said = tmp_path / "said"
    said.unlink(missing_ok=True)
    code = (
        f"{fake}\nsource {script}; {tab}; {line}; s=$?; "
        f'cat "{said}" 2>/dev/null; echo status=$s'
    )
    reports = Path(_step_path(script).replace("$HOME", str(tmp_path))).parent
    steps = {
        "HOME": str(tmp_path),
        "PATH": "/usr/bin:/bin",
        "MH_NOW": str(reports / WATCH.now),
        "MH_DONE": str(reports / WATCH.done),
    }
    return run_bash(code, steps)


def _code(*numbers: int) -> str:
    """The codes `home` ends with when steps `numbers` are chosen, in turn."""
    return " ".join(str(STEP_EXIT_BASE + number) for number in numbers)


def _tabs(tmp_path: Path) -> int:
    """How many browser tabs mh opened."""
    tabs = tmp_path / "tabs"
    return len(tabs.read_text().splitlines()) if tabs.exists() else 0


def _lines(done: subprocess.CompletedProcess[str]) -> list[str]:
    """What the fake image said, in order, and the final status."""
    return [line for line in done.stdout.splitlines() if ":" in line or "=" in line]


def test_a_step_chosen_runs_then_the_page_comes_back(tmp_path: Path) -> None:
    """Step 3 (`history`) runs, then `home` again, which ends with 0."""
    done = _bash(tmp_path, "mh", _code(3))
    assert _lines(done) == ["home:relayed", "ran:history", "home:relayed", "status=0"]
    assert "Next time, type it directly: mh history" in done.stderr


def test_two_steps_in_a_row(tmp_path: Path) -> None:
    """Each step chosen runs in turn; a writer gets the photos writable."""
    done = _bash(tmp_path, "mh", _code(2, 3))
    assert _lines(done) == [
        "home:relayed",
        "ran:clean",
        "home:relayed",
        "ran:history",
        "home:relayed",
        "status=0",
    ]


@pytest.mark.parametrize(("code", "status"), [("0", 0), ("1", 1), ("125", 125)])
def test_quit_or_an_error_ends_the_loop_with_its_code(
    tmp_path: Path, code: str, status: int
) -> None:
    """0 (Quit, Ctrl+C), an error, a code naming no step: no step runs."""
    done = _bash(tmp_path, "mh", code)
    assert _lines(done) == ["home:relayed", f"status={status}"]


def test_browse_from_home_runs_the_step_its_apply_now_chose(tmp_path: Path) -> None:
    """0243: browse opened from home ends on step 2: `clean` runs, then home again."""
    done = _bash(tmp_path, "mh", (_code(4), _code(2)))
    assert _lines(done) == [
        "home:relayed",
        "browse:relayed",
        "ran:clean",
        "home:relayed",
        "status=0",
    ]


@pytest.mark.parametrize("ended", ["0", "1", "125"])
def test_browse_closed_or_failed_goes_back_home(tmp_path: Path, ended: str) -> None:
    """0243: browse closed (⌂ Home), failed, or a code naming no step: home again."""
    done = _bash(tmp_path, "mh", (_code(4), ended))
    assert _lines(done) == [
        "home:relayed",
        "browse:relayed",
        "home:relayed",
        "status=0",
    ]


def test_browse_typed_alone_relays_its_step(tmp_path: Path) -> None:
    """0512: `mh browse` alone: `mh` runs its *Apply now*, then opens home."""
    done = _bash(tmp_path, "mh browse", "")
    assert _lines(done) == ["browse:relayed", "status=0"]


def test_home_typed_alone_does_not_relay(tmp_path: Path) -> None:
    """`mh home` has no loop to read the code: the page copies the command instead."""
    done = _bash(tmp_path, "mh home", "")
    assert _lines(done) == ["home:alone", "status=0"]


def test_one_tab_for_the_home_page_and_the_pages_it_opens(tmp_path: Path) -> None:
    """0280: home opens the tab; review and home again show in it, no new tab."""
    done = _bash(tmp_path, "mh", _code(5, 3))
    assert _lines(done) == [
        "home:relayed",
        "review:relayed",
        "home:relayed",
        "ran:history",
        "home:relayed",
        "status=0",
    ]
    assert _tabs(tmp_path) == 1


def test_a_console_step_rings_the_bell_a_page_does_not(tmp_path: Path) -> None:
    """0285: BEL before `history` (it may ask), none before `review` (a page)."""
    console = _bash(tmp_path, "mh", _code(3))
    assert console.stderr.count("\a") == 1
    page = _bash(tmp_path, "mh", _code(5))
    assert "\a" not in page.stderr


def test_a_page_typed_alone_opens_its_tab_with_the_home_link(tmp_path: Path) -> None:
    """0512: `mh review` alone: its own tab, its "Back to the home page" relayed."""
    done = _bash(tmp_path, "mh review", "")
    assert _lines(done) == ["review:relayed", "status=0"]
    assert _tabs(tmp_path) == 1


def test_a_page_typed_goes_back_home_in_the_same_tab(tmp_path: Path) -> None:
    """0512: `mh browse` typed, *Back to the home page*: home opens, one tab only."""
    done = _bash(tmp_path, "mh browse", ("0", str(int(ExitCode.GO_HOME))))
    assert _lines(done) == ["browse:relayed", "home:relayed", "status=0"]
    assert _tabs(tmp_path) == 1


def test_a_page_typed_applies_its_step_then_goes_home(tmp_path: Path) -> None:
    """0512: *Apply now* on a page typed: its step runs, then the home page."""
    done = _bash(tmp_path, "mh browse", ("0", _code(3)))
    assert _lines(done) == [
        "browse:relayed",
        "ran:history",
        "home:relayed",
        "status=0",
    ]


@pytest.mark.parametrize("code", [0, 1, int(ExitCode.PAGE_CLOSED), 125, 130])
def test_a_page_typed_ending_otherwise_opens_no_home(tmp_path: Path, code: int) -> None:
    """0512: any other end (its tab closed, Docker's own code): the prompt, its code."""
    done = _bash(tmp_path, "mh browse", ("0", str(code)))
    assert _lines(done) == ["browse:relayed", f"status={code}"]


def test_powershell_goes_home_after_a_page_typed(tmp_path: Path) -> None:
    """0512: mh.ps1 tells the page, then hands its code to the home loop."""
    runtime = replace(
        make_runtime(make_locations(tmp_path)), mounts=MountTable(frozenset())
    )
    text = render_script(launcher_script(runtime, Shell.POWERSHELL, _COMMANDS))
    go = int(ExitCode.GO_HOME)
    assert f"'-e', '{_RELAY}', '-e', '{TYPED_VARIABLE}=1')" in text
    asked = text.index(f"if ($alone -and ($status -eq {go} -or")
    handed = text.index("$global:MediaHygieneFrom = $asked")
    assert text.index("docker run --rm") < asked < handed
    loop = text[text.index("function global:_mh_home {") :]
    kept = f"if ($global:MediaHygieneFrom -ne {go}) {{ $status = "
    assert loop.index(kept) < loop.index("while ($true) {")


def test_powershell_holds_the_same_loop_in_ascii() -> None:
    """mh.ps1: home relayed by the loop only, the step read from the menu, then home."""
    with using(Locale.FR):
        text = render_script(launcher_script(accented_runtime(), None, _COMMANDS))
    assert text.isascii()
    alone = text.index("    if ($rest.Count -eq 0) {")
    assert text.index("        _mh_home @typed", alone) < text.index("docker run --rm")
    assert "function global:_mh_home {" in text
    assert (
        "            try { _mh_watch @typed } finally { "
        "$global:MediaHygieneRelay = $null; $global:MediaHygieneTab = $null }" in text
    )
    assert (
        f"        if ($status -le {STEP_EXIT_BASE} -or $status -ge {SIGNAL_EXIT_BASE})"
        " { return }"
    ) in text
    assert (
        "$relay = @(if ($global:MediaHygieneRelay -and $command -in @('home', "
        f"'browse', 'review')) {{ '-e', '{_RELAY}' }})"
    ) in text
    # 0285: a console step brings this window forward (COM, no Add-Type), a page not.
    forward = text[text.index("function global:_mh_forward($command) {") :]
    forward = forward[: forward.index("\n}\n")]
    assert "if ($command -in @('home', 'browse', 'review')) { return }" in forward
    assert "(New-Object -ComObject WScript.Shell)" not in forward  # one object, kept
    assert "$shell = New-Object -ComObject WScript.Shell" in forward
    assert "if (-not $shell.AppActivate($PID))" in forward
    # Measured 2026-10-21: AppActivate does nothing in Windows Terminal; the bell (its
    # taskbar button flashes with bellStyle "taskbar") and the sound come first.
    bell = forward.index("Write-Host -NoNewline ([char]7)")
    assert bell < forward.index("[Media.SystemSounds]::Exclamation.Play()")
    assert bell < forward.index("AppActivate")
    assert "Add-Type" not in forward
    assert text.count('\n        _mh_forward "$($words[0])"') == 1  # a menu step
    # A form's step, and a console step the server kept up for (0355).
    assert text.count('\n            _mh_forward "$($words[0])"') == 1
    assert text.count('; _mh_forward "$($words[0])" }') == 1
    # 0280: one tab, opened by the first page of the loop; later pages show in it.
    assert "        if ($page -and -not $global:MediaHygieneTab) {" in text
    assert "            $tab = $true" in text
    # 0243: a page a step opened (browse) may end on a step, run next.
    assert (
        "        try { mh @words @typed } finally { $global:MediaHygieneRelay = $null;"
        " $global:MediaHygieneTab = $null }" in text
    )
    assert "        if (-not $chosen -and $after) { $status = 0; continue }" in text
    assert "            @relay `" in text


def test_a_page_whose_tab_was_closed_ends_the_loop(tmp_path: Path) -> None:
    """0262: browse opened from home, its tab closed: prompt back, home not again."""
    done = _bash(tmp_path, "mh", (_code(4), str(int(ExitCode.PAGE_CLOSED))))
    assert _lines(done) == ["home:relayed", "browse:relayed", "status=0"]


def test_home_whose_tab_was_closed_ends_the_loop_with_0(tmp_path: Path) -> None:
    """0262: the home page's own tab closed: prompt back with 0, nothing run."""
    done = _bash(tmp_path, "mh", str(int(ExitCode.PAGE_CLOSED)))
    assert _lines(done) == ["home:relayed", "status=0"]


def test_the_powershell_loop_ends_on_a_closed_page(tmp_path: Path) -> None:
    """0262: the same rule in mh.ps1, before home would open again."""
    runtime = replace(
        make_runtime(make_locations(tmp_path)), mounts=MountTable(frozenset())
    )
    text = render_script(launcher_script(runtime, Shell.POWERSHELL, _COMMANDS))
    code = int(ExitCode.PAGE_CLOSED)
    closed = f"if ($status -eq {code}) {{"
    assert text.index(closed) < text.index(f"if ($status -le {STEP_EXIT_BASE}) {{")
    # Home itself closed (not a page it opened): back to that test, never `return`.
    again = f"if ($status -eq {code}) {{ continue }}"
    assert text.index(again) < text.index(
        f"if ($status -le {STEP_EXIT_BASE} -or $status -ge {SIGNAL_EXIT_BASE})"
    )
    assert "if ($global:MediaHygieneShortcut) { exit 0 }" in text


def _step_path(script: Path) -> str:
    """The one-shot file's path as the bash `mh` names it, `$HOME` unexpanded."""
    found = re.search(r'-f "([^"]+\.mh-step\.json)"', script.read_text())
    assert found
    return found[1]


def _step_file(tmp_path: Path) -> Path:
    """Where the bash `mh` of `_bash` reads the words of a form (the reports folder)."""
    return Path(_step_path(tmp_path / "mh.sh").replace("$HOME", str(tmp_path)))


def test_a_form_s_words_run_once_then_the_file_is_gone(tmp_path: Path) -> None:
    """0266: the fields code runs the one-shot file's words, `Noël 2025` one of them."""
    _bash(tmp_path, "true", "0")
    step = _step_file(tmp_path)
    step.parent.mkdir(parents=True, exist_ok=True)
    write_step(step.parent, ("album", "Noël 2025", "--category", "Noël"))
    code = str(STEP_EXIT_BASE + FIELDS_STEP)
    done = _bash(tmp_path, "mh", code)
    assert _lines(done) == [
        "home:relayed",
        "ran:album|Noël 2025|--category|Noël",
        "home:relayed",
        "status=0",
    ]
    assert not step.exists()


def test_a_page_chosen_runs_from_the_file_without_mh_menu_nor_bell(
    tmp_path: Path,
) -> None:
    """0354: a step from the file: no `mh menu` container; a page rings no bell."""
    _bash(tmp_path, "true", "0")
    step = _step_file(tmp_path)
    step.parent.mkdir(parents=True, exist_ok=True)
    write_step(step.parent, ("browse",))
    done = _bash(tmp_path, "mh", str(STEP_EXIT_BASE + FIELDS_STEP))
    assert _lines(done) == [
        "home:relayed",
        "browse:relayed",
        "home:relayed",
        "status=0",
    ]
    assert not (tmp_path / "menus").exists()
    assert "\a" not in done.stderr
    assert not step.exists()


def test_a_console_step_from_the_file_rings_the_bell(tmp_path: Path) -> None:
    """0285 kept: a step that asks in the terminal rings it, as from `mh menu`."""
    _bash(tmp_path, "true", "0")
    step = _step_file(tmp_path)
    step.parent.mkdir(parents=True, exist_ok=True)
    write_step(step.parent, ("history",))
    done = _bash(tmp_path, "mh", str(STEP_EXIT_BASE + FIELDS_STEP))
    assert "ran:history" in _lines(done)
    assert "\a" in done.stderr


def test_a_file_left_behind_never_runs_for_a_numbered_step(tmp_path: Path) -> None:
    """A step chosen by its number runs that step, whatever file is there."""
    _bash(tmp_path, "true", "0")
    step = _step_file(tmp_path)
    step.parent.mkdir(parents=True, exist_ok=True)
    write_step(step.parent, ("album", "Old", "--category", "Old"))
    done = _bash(tmp_path, "mh", _code(3))
    assert _lines(done) == ["home:relayed", "ran:history", "home:relayed", "status=0"]
    assert step.exists()


_SIGNALS: Final = (int(ExitCode.INTERRUPTED), SIGNAL_EXIT_BASE + 15)  # Ctrl+C, SIGTERM


def test_the_step_range_never_reaches_a_signal_s_code() -> None:
    """0287: every step code, the form's included, sits below Docker's and the signals'.

    Above the tool's own codes (0-3), below 125 (Docker's own, then 128 + n): Ctrl+C
    (130) can never name a step, and a menu longer than `FIELDS_STEP` steps fails here.
    """
    docker_codes = 125
    assert max(code for code in ExitCode if code < SIGNAL_EXIT_BASE) < STEP_EXIT_BASE
    assert STEP_EXIT_BASE + FIELDS_STEP < docker_codes <= SIGNAL_EXIT_BASE
    assert ExitCode.INTERRUPTED >= SIGNAL_EXIT_BASE


@pytest.mark.parametrize("code", _SIGNALS)
def test_ctrl_c_on_home_ends_the_loop(tmp_path: Path, code: int) -> None:
    """0287: home interrupted: prompt back with its code, no step, home not again."""
    done = _bash(tmp_path, "mh", str(code))
    assert _lines(done) == ["home:relayed", f"status={code}"]


@pytest.mark.parametrize("code", _SIGNALS)
def test_ctrl_c_during_a_step_ends_the_loop(tmp_path: Path, code: int) -> None:
    """0287: a step interrupted (history, or a page it opened): home not again."""
    (tmp_path / "ran").write_text(f"{code}\n")
    done = _bash(tmp_path, "mh", _code(3))
    assert _lines(done) == ["home:relayed", "ran:history", f"status={code}"]
    browse = _bash(tmp_path, "mh", (_code(4), str(code)))
    assert _lines(browse) == ["home:relayed", "browse:relayed", f"status={code}"]


def test_the_powershell_loop_ends_on_a_signal_s_code(tmp_path: Path) -> None:
    """0287: mh.ps1 checks a signal's code before it would open home or read a step."""
    runtime = replace(
        make_runtime(make_locations(tmp_path)), mounts=MountTable(frozenset())
    )
    text = render_script(launcher_script(runtime, Shell.POWERSHELL, _COMMANDS))
    ended = (
        f"if ($status -ge {SIGNAL_EXIT_BASE}) "
        "{ $global:LASTEXITCODE = $status; return }"
    )
    assert text.index(ended) < text.index(f"if ($status -le {STEP_EXIT_BASE}) {{")
    assert text.index(ended) < text.index("$steps = @(mh @color menu)")


def test_a_console_step_runs_while_the_server_stays_up(tmp_path: Path) -> None:
    """0355: the page asks `history`: it runs here, the server not started again."""
    (tmp_path / "asks").write_text("history\n")
    done = _bash(tmp_path, "mh", "0")
    assert _lines(done) == ["home:relayed", "ran:history", "status=0"]
    reports = _step_file(tmp_path).parent
    assert (reports / WATCH.done).read_text() == '{"id": "s1", "code": 0}\n'
    assert not (reports / WATCH.running).exists()
    assert not (reports / WATCH.now).exists()
    assert not (tmp_path / "menus").exists()


def test_a_quiet_step_has_no_terminal_and_leaves_its_lines(tmp_path: Path) -> None:
    """0586: `undo --yes` beside the server: no port, its id, its output in the file."""
    (tmp_path / "asks").write_text("quiet undo\n")
    (tmp_path / "ran").write_text("4\n")
    done = _bash(tmp_path, "mh", "0")
    assert _lines(done) == ["home:relayed", "ran:undo:quiet", "status=0"]
    reports = _step_file(tmp_path).parent
    lines = (reports / WATCH.output).read_text("utf-8").splitlines()
    assert "undone line" in lines
    assert "a warning" in lines
    assert "undone line" in done.stderr  # the console shows it too
    assert "Started from the page: mh undo" in done.stderr
    assert "Next time, type it directly" not in done.stderr
    # The step's own exit code, not the one of the copy.
    assert (reports / WATCH.done).read_text() == '{"id": "s1", "code": 4}\n'


def test_powershell_runs_a_quiet_step_in_this_very_window(tmp_path: Path) -> None:
    """0506: no job, no second process, nothing compiled (Avast); one line said."""
    runtime = make_runtime(make_locations(tmp_path))
    text = render_script(launcher_script(runtime, Shell.POWERSHELL, _COMMANDS))
    start = text.index("function global:_mh_quiet(")
    quiet = text[start : text.index("\n}\n", start)]
    assert "mh @line *>&1 | ForEach-Object {" in quiet
    for refused in ("Start-Job", "Start-Process", "Add-Type", "Invoke-Expression"):
        assert refused not in quiet
    assert "$global:MediaHygieneStep = $null" in quiet[quiet.index("finally") :]
    assert WATCH.output in quiet
    assert "if ($global:MediaHygieneStep) { $tty = @() }" in text
    assert f"$relay += '-e', \"{STEP_VARIABLE}=$($global:MediaHygieneStep.id)\"" in text
    assert "-or $global:MediaHygieneStep) { $page = @() }" in text


def test_a_question_during_a_quiet_step_is_told_to_the_page(tmp_path: Path) -> None:
    """The cloud, push and pull ask through `_mh_ask`, never a bare `Read-Host`."""
    runtime = make_runtime(make_locations(tmp_path))
    text = render_script(launcher_script(runtime, Shell.POWERSHELL, _COMMANDS))
    start = text.index("function global:_mh_ask(")
    asks = text[start : text.index("\n}\n", start)]
    assert """'", "asks": true}'""" in asks
    assert "_mh_forward ''" in asks
    for name in ("_mh_cloud", "_mh_push", "_mh_pull"):
        first = text.index(f"function global:{name}")
        body = text[first : text.index("\n}\n", first)]
        assert "Read-Host" not in body, name


def test_a_step_file_read_half_written_waits_for_the_whole(tmp_path: Path) -> None:
    """0482: an empty step file is read again, never run as `mh` alone (home twice)."""
    (tmp_path / "asks").write_text("history\n")
    (tmp_path / "half").touch()
    done = _bash(tmp_path, "mh", "0")
    assert _lines(done) == ["home:relayed", "ran:history", "status=0"]


def test_a_page_step_still_ends_the_server_kept_up(tmp_path: Path) -> None:
    """0355: a page needs the port: the server ends, the page runs, then home again."""
    _bash(tmp_path, "true", "0")
    step = _step_file(tmp_path)
    step.parent.mkdir(parents=True, exist_ok=True)
    write_step(step.parent, ("browse",))
    done = _bash(tmp_path, "mh", str(STEP_EXIT_BASE + FIELDS_STEP))
    assert _lines(done) == [
        "home:relayed",
        "browse:relayed",
        "home:relayed",
        "status=0",
    ]


def test_powershell_watches_the_server_in_the_background(tmp_path: Path) -> None:
    """0355: started detached, its end seen without a docker call per poll, stopped."""
    runtime = make_runtime(make_locations(tmp_path))
    text = render_script(launcher_script(runtime, Shell.POWERSHELL, _COMMANDS))
    start = text.index("function global:_mh_watch {")
    watch = text[start : text.index("\n}\n", start)]
    assert "$global:MediaHygieneDetach = $cid" in watch
    assert "Start-Process -FilePath docker -ArgumentList 'wait', $id" in watch
    assert "while (-not $waiter.HasExited) {" in watch
    assert "Start-Sleep -Milliseconds 250" in watch
    # wait, stop on a folder plugged in or removed (0359), on a drive to let go (0788),
    # on Ctrl+C: never per poll
    assert watch.count("docker ") == 4
    assert "if (-not $ended) { $null = docker stop $id" in watch
    assert "[IO.File]::WriteAllText($done," in watch  # no byte order mark
    assert "if ($detach) { $tty = @('-d', '--cidfile', $detach) }" in text
    assert (
        f"if ($detach -and $command -in @('home')) {{ $relay = @('-e', '{_KEPT}', "
        f"'-e', '{QUIET_VARIABLE}=1') }}" in text
    )


def test_an_audit_asking_for_the_gone_review_opens_it(tmp_path: Path) -> None:
    """The audit ends with GONE_REVIEW: a success, then `mh review --gone`."""
    (tmp_path / "ran").write_text(f"{int(ExitCode.GONE_REVIEW)}\n")
    done = _bash(tmp_path, "mh audit", "0")
    assert _lines(done) == ["review:relayed", "status=0"]
    assert _tabs(tmp_path) == 1


def test_another_command_ending_with_that_code_opens_nothing(tmp_path: Path) -> None:
    """Only `audit` asks for the review: any other command keeps its code."""
    (tmp_path / "ran").write_text(f"{int(ExitCode.GONE_REVIEW)}\n")
    done = _bash(tmp_path, "mh history", "0")
    assert _lines(done) == ["ran:history", f"status={int(ExitCode.GONE_REVIEW)}"]


def test_powershell_opens_the_gone_review_after_the_audit(tmp_path: Path) -> None:
    """The same rule in mh.ps1: the audit's code made a success, then the page."""
    runtime = replace(
        make_runtime(make_locations(tmp_path)), mounts=MountTable(frozenset())
    )
    text = render_script(launcher_script(runtime, Shell.POWERSHELL, _COMMANDS))
    code = int(ExitCode.GONE_REVIEW)
    asked = f"$follow = $command -eq 'audit' -and $status -eq {code}"
    assert text.index(asked) < text.index("if ($follow) { mh review --gone @typed }")


_CRASHED: Final = str(int(ExitCode.CRASHED))
_KILLED: Final = str(int(ExitCode.KILLED))


@pytest.mark.parametrize("code", [_CRASHED, _KILLED])
def test_a_crashed_home_server_starts_again_once(tmp_path: Path, code: str) -> None:
    """0365: a crash (its own code, Docker's kill) starts the page again, said once."""
    done = _bash(tmp_path, "mh", code)
    assert _lines(done) == ["home:relayed", "home:relayed", "status=0"]
    assert "stopped unexpectedly: started again" in done.stderr


def test_two_crashes_in_a_row_end_the_loop(tmp_path: Path) -> None:
    """0365: crashed again within a minute: the prompt back, with the reason."""
    done = _bash(tmp_path, "mh", f"{_CRASHED} {_KILLED}")
    assert _lines(done) == ["home:relayed", "home:relayed", f"status={_KILLED}"]
    assert "twice in a row" in done.stderr


def test_the_powershell_loop_starts_a_crashed_server_again(tmp_path: Path) -> None:
    """0365: the same rule in mh.ps1, before a code ends the loop."""
    runtime = replace(
        make_runtime(make_locations(tmp_path)), mounts=MountTable(frozenset())
    )
    text = render_script(launcher_script(runtime, Shell.POWERSHELL, _COMMANDS))
    crashed = f"if (@({_CRASHED}, {_KILLED}) -contains $status) {{"
    ends = f"if ($status -le {STEP_EXIT_BASE} -or $status -ge {SIGNAL_EXIT_BASE})"
    assert text.index(crashed) < text.index(ends)
    assert "$crashed = Get-Date" in text


def test_a_folder_removed_during_the_session_restarts_the_server_once(
    tmp_path: Path,
) -> None:
    """0359: a folder leaving: the server stopped, started again without it, one tab."""
    photos = tmp_path / "stick"
    photos.mkdir()
    (tmp_path / "unplug").write_text(f"{photos}\n")
    data = (Volume(str(photos), Path("/data/stick")),)
    done = _bash(tmp_path, "mh", Unplugged("0 0", data))
    assert _lines(done) == [
        "home:relayed",
        "stopped:home1",
        "home:relayed",
        "status=0",
    ]
    assert "plugged in or removed" in done.stderr
    assert f"{photos}: not plugged in, shown once it is" in done.stderr
    assert _tabs(tmp_path) <= 1


def test_a_command_still_refuses_a_missing_folder(tmp_path: Path) -> None:
    """0359: only the home server starts without it; a command says to plug it in."""
    missing = tmp_path / "stick"
    data = (Volume(str(missing), Path("/data/s")),)
    done = _bash(tmp_path, "mh history", Unplugged("0", data))
    assert "cannot be found: plug its disk in" in done.stderr
    assert _lines(done) == ["status=2"]


def test_powershell_follows_the_folders_during_the_session(tmp_path: Path) -> None:
    """0359: mh.ps1 polls the folders, stops the server on a change, starts it again."""
    runtime = make_runtime(make_locations(tmp_path))
    built = launcher_script(runtime, Shell.POWERSHELL, _COMMANDS)
    stick = Volume("E:\\Photos", Path("/data/e/Photos"))
    text = render_script(replace(built, data=(stick,)))
    code = int(ExitCode.REMOUNT)
    assert "if ($global:MediaHygieneDetach) { Write-Host" in text
    assert "not plugged in, shown once it is" in text
    assert "(_mh_there \"E:\\Photos\")) { '-v';" in text
    assert "(_mh_present) -ne $seen" in text
    assert f"if ($moved) {{ $global:LASTEXITCODE = {code}; return }}" in text
    assert text.index(f"if ($status -eq {code}) {{") < text.index("$crashed = Get-Date")

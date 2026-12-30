r"""The channel between `mh` and the pages of its home server: files, no socket.

`mh` alone starts the home server in the background and watches the reports folder four
times a second (`_mh_watch`, `mh_menu.ps1.j2` and `mh.sh.j2`). Whatever a page wants
done outside the server's own container goes through the files of `WatchFiles`:

1. the server writes `now` (an id, the words of the command, `quiet`) and `asked` (what
   the page shows of it: the command, whether it can be stopped, how it is taken back);
2. `mh` removes `now`, writes `running` (the same id) and runs the command as if it had
   been typed: a container of its own with the mounts it needs, or, for a command of the
   host (`push`, `shortcut`…), Windows itself. The server stays up, and stays as it was
   mounted: it is never given more rights for a step;
3. `mh` writes `done` (the id and the exit code) and removes `running`.

**In the window or quiet.** A step that may ask something runs in the window of `mh`,
brought forward (0355). A step that asks nothing runs *quiet* (0506, 0586): no terminal,
no bell, each line it prints copied to `output`, shown as it grows (`step_output`).
`runs_quiet` is the only place that says which; adding a verb there is all a new
background step needs. A writing command is quiet only with `--yes`, and only the server
adds it, after the page's own confirmation: one question, never two.

**A question all the same** (a push whose target is new, photos in OneDrive's cloud):
`mh` puts `"asks": true` in `running`, brings its window forward, and takes it off once
answered (`_mh_ask`); the page says where the question waits.

**Stop.** The page writes `stop` (the id). The step's container knows its id
(`STEP_VARIABLE`) and looks for that file: it then ends as on Ctrl+C, the current file
finished, the journal closed (`services/step_stop.py`). A command of the host has nobody
to look: `stoppable` says no, and the page shows no button.

**The tab closed** changes nothing: the page opened again finds `running` or `done`.
`mh` tells the server it knows all this with `QUIET_VARIABLE`; an older one runs every
step in its window.
"""

from __future__ import annotations

import json
import os
from contextlib import suppress
from dataclasses import dataclass
from typing import TYPE_CHECKING, Final

if TYPE_CHECKING:
    from pathlib import Path

QUIET_VARIABLE: Final = "MEDIA_HYGIENE_LAUNCHER_QUIET"  # `1`: `mh` runs quiet steps
STEP_VARIABLE: Final = "MEDIA_HYGIENE_STEP"  # the id of the step, in its container
# They ask nothing, or run on the host with `_mh_ask`.
_ALWAYS_QUIET: Final = frozenset({"audit", "share"})
_HOST_QUIET: Final = frozenset({"shortcut", "explorer", "folders", "push", "pull"})
# Quiet once confirmed in the page: the words then hold `--yes`.
CONFIRMED: Final = frozenset({"clean", "import", "sort", "undo", "purge", "shrink"})
# The password of a NAS, a phone, a page: never without the window or a port.
_WITH_WINDOW: Final = frozenset({"--backup", "--phone", "--chain", "--pick"})
YES: Final = "--yes"
_JOURNALED: Final = frozenset({"clean", "import", "sort", "shrink"})


@dataclass(frozen=True, slots=True)
class WatchFiles:  # pylint: disable=too-many-instance-attributes  # one per file
    """The value of the variable, and the files `mh` and the server share."""

    # `MEDIA_HYGIENE_LAUNCHER_STEPS` of an `mh` that keeps the server up
    kept: str = "3"
    now: str = ".mh-step-now.json"  # a step to run now, the server still up
    asked: str = ".mh-step-asked.json"  # by the server: what the page shows of it
    # written by `mh`: the id of the step it runs
    running: str = ".mh-step-running.json"
    done: str = ".mh-step-done.json"  # written by `mh`: the id and the exit code
    output: str = ".mh-step-output.txt"  # by `mh`: the lines of a quiet step
    stop: str = ".mh-step-stop.json"  # by the server: the id of the step to stop
    cid: str = ".mh-home.cid"  # the home server's container id (`docker run --cidfile`)
    code: str = ".mh-home.code"  # its exit code, written by `docker wait`
    # `import --phone --free` beside the server (0694): the files to tick, by `mh`,
    # then what the page ended on, by the server (`services/phone_here`)
    phone_asked: str = ".mh-phone-page.json"
    phone_ended: str = ".mh-phone-ended.json"


WATCH: Final = WatchFiles()


def quiet_steps() -> bool:
    """Tell whether `mh` runs the steps that ask nothing without its window.

    Returns:
        True for an `mh` that said so to the home server.
    """
    return os.environ.get(QUIET_VARIABLE) == "1"


def runs_quiet(words: tuple[str, ...]) -> bool:
    """Tell whether a step needs nobody in the window of `mh`.

    Args:
        words: The command's words, without `mh`.

    Returns:
        True when its output goes to the page.
    """
    if not words or _WITH_WINDOW.intersection(words):
        return False
    if words[0] in CONFIRMED:
        return YES in words
    return words[0] in _ALWAYS_QUIET | _HOST_QUIET


def confirmed(words: tuple[str, ...]) -> tuple[str, ...]:
    """The words of a step the user confirmed in the page: it does not ask again.

    Args:
        words: The command's words, without `mh`.

    Returns:
        Them with `--yes`; unchanged when `mh` would ask in its window all the same.
    """
    if not quiet_steps() or not words or words[0] not in CONFIRMED or YES in words:
        return words
    return (*words, YES)


def stoppable(words: tuple[str, ...]) -> bool:
    """Tell whether the page can stop a quiet step: one running in a container.

    Args:
        words: The command's words, without `mh`.

    Returns:
        False for a command `mh` runs on the host.
    """
    return runs_quiet(words) and words[0] not in _HOST_QUIET


def taken_back(words: tuple[str, ...]) -> bool:
    """Tell whether `undo` takes a step back.

    Args:
        words: The command's words, without `mh`.

    Returns:
        True for a journaled one.
    """
    return bool(words) and words[0] in _JOURNALED


def ask_stop(folder: Path, step: str) -> None:
    """Ask the step running to end, as Ctrl+C would.

    Args:
        folder: The reports folder.
        step: Its id.

    Raises:
        OSError: The folder cannot be written.
    """
    target = folder / WATCH.stop
    beside = target.with_name(target.name + ".tmp")
    beside.write_text(json.dumps({"id": step}), "utf-8")
    beside.replace(target)


def stop_asked(folder: Path, step: str) -> bool:
    """Tell whether the page asked this very step to stop.

    Args:
        folder: The reports folder.
        step: Its id.

    Returns:
        True once asked; False for another step's file, or none.
    """
    return (said_in(folder / WATCH.stop) or {}).get("id") == step


def forget_step(folder: Path) -> None:
    """Drop the output and the stop of the last step: the next one starts clean.

    Args:
        folder: The reports folder.
    """
    for name in (WATCH.output, WATCH.stop, WATCH.asked):
        with suppress(OSError):
            (folder / name).unlink(missing_ok=True)


def said_in(file: Path) -> dict[str, object] | None:
    """Read one file of the channel.

    Args:
        file: The file.

    Returns:
        What it says; None when absent, unreadable or half written.
    """
    try:  # `-sig`: Windows PowerShell 5.1 may write a byte order mark.
        said = json.loads(file.read_text("utf-8-sig"))
    except OSError, ValueError:
        return None
    return said if isinstance(said, dict) else None

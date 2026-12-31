"""What the files `mh` and the home server share say of a step (`step_channel`)."""

from __future__ import annotations

from typing import TYPE_CHECKING, Final

from media_hygiene.services.step_channel import WATCH, WatchFiles, said_in
from media_hygiene.services.step_next import read_next, read_summary
from media_hygiene.services.step_progress import read_progress, step_lost

if TYPE_CHECKING:
    from pathlib import Path

__all__ = ("PHONE_PAGE", "WATCH", "StepState", "WatchFiles", "read_state")
_NOTED: Final = ("quiet", "stops", "command", "undo")
PHONE_PAGE: Final = "/phone/"  # the page freeing a phone, served beside a step (0694)


class StepState:
    """What `GET /api/step` says, the values the page compares."""

    IDLE: Final = "idle"
    WAITING: Final = "waiting"  # written, not yet taken by `mh`
    RUNNING: Final = "running"
    DONE: Final = "done"


def read_state(folder: Path) -> dict[str, object]:
    """Read the files of the steps, the most advanced first.

    Args:
        folder: The reports folder.

    Returns:
        The state, its id and, once done, its exit code.
    """
    for name, state in (
        (WATCH.now, StepState.WAITING),
        (WATCH.running, StepState.RUNNING),
        (WATCH.done, StepState.DONE),
    ):
        said = said_in(folder / name)
        if said is not None:
            found = {"state": state, "id": said.get("id"), "code": said.get("code")}
            found |= _asked(folder, said)
            line = read_next(folder) if state == StepState.DONE else None
            if line is not None:
                found["next"] = line  # the step's 👉 line, for its end toast (0762)
            summary = (
                read_summary(folder)
                if state == StepState.DONE and said.get("code") == 0
                else None
            )
            if summary is not None:
                found["summary"] = (
                    summary  # its last ✅ line, said before the 👉 (0798)
                )
            progress = read_progress(folder)  # a step that writes says how far (0361)
            if state == StepState.RUNNING and step_lost(folder):
                found["lost"] = True  # its window closed: no more pulse (0632)
            asked_at = _phone_waits(folder) if state == StepState.RUNNING else ""
            if asked_at:
                found["page"] = PHONE_PAGE  # the tab opens the page to tick (0694)
                found["page_asked"] = asked_at  # another round, another one (0729)
            return found if progress is None else found | {"progress": progress}
    return {"state": StepState.IDLE, "id": None, "code": None}


def _asked(folder: Path, said: dict[str, object]) -> dict[str, object]:
    """What the server noted of the step when it handed it over.

    Args:
        folder: The reports folder.
        said: The file of `mh`, or of the server, that tells its state.

    Returns:
        `quiet`, `stops`, `command` and `undo`; `asks` while a question waits in the
        window of `mh`; nothing for a step another server handed.
    """
    asked = said_in(folder / WATCH.asked) or {}
    if asked.get("id") != said.get("id"):
        return {}
    kept = {key: asked[key] for key in _NOTED if key in asked}
    return kept | ({"asks": True} if said.get("asks") else {})


def _phone_waits(folder: Path) -> str:
    """Tell when `mh` asked for the phone's files to be ticked, while it waits.

    Args:
        folder: The reports folder.

    Returns:
        When it asked, in nanoseconds (text: too long for a number of the page);
        empty when it asked nothing, or once the page has ended.
    """
    try:
        asked = (folder / WATCH.phone_asked).stat().st_mtime_ns
    except OSError:
        return ""
    return "" if (folder / WATCH.phone_ended).exists() else str(asked)

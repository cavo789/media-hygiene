"""0788: the USB sticks the home page lets go of, and where a stick removed stands."""

from __future__ import annotations

import asyncio
import json
from dataclasses import replace
from http import HTTPStatus
from typing import TYPE_CHECKING, Final, cast

import pytest

from media_hygiene.console.page_progress import AuditPhase
from media_hygiene.review.ending import Ending
from media_hygiene.review.home_eject_api import EJECT_PATH
from media_hygiene.review.http import Request
from media_hygiene.review.lan_paths import phone_may
from media_hygiene.review.step_watch import WATCH, keep_step
from media_hygiene.services.eject_state import (
    EJECT_FILE,
    Ejecting,
    EjectState,
    ejecting,
    removable_drives,
)
from media_hygiene.services.folders_handed import HANDED_FOLDER, HANDED_NAME
from media_hygiene.services.home_tags_models import TagsPhase
from media_hygiene.services.step_channel import QUIET_VARIABLE, runs_quiet, stoppable
from tests.support.home_app import home_app_of
from tests.support.runtime import make_locations, make_runtime

if TYPE_CHECKING:
    from pathlib import Path

    from media_hygiene.review.home_app import HomeApp
    from media_hygiene.services.home_audit import HomeAudit
    from media_hygiene.services.home_tags import HomeTags

_READ: Final = Request("GET", EJECT_PATH, {"host": "127.0.0.1"}, b"")


class _State:
    """The state of a run that never ran: its phase alone is read."""

    def __init__(self, phase: AuditPhase | TagsPhase) -> None:
        """Keep the phase."""
        self.phase = phase

    def state(self) -> _State:
        """Read as a run is."""
        return self


def _app(tmp_path: Path) -> HomeApp:
    """The home page's app, with a cache that holds what `mh` hands."""
    runtime = make_runtime(make_locations(tmp_path))
    runtime.locations.reports_dir.mkdir(parents=True, exist_ok=True)
    idle = cast("HomeAudit", _State(AuditPhase.IDLE))
    app = home_app_of(runtime, idle)(Ending())
    return replace(app, cache_dir=tmp_path / "cache")


def _hand(cache: Path, removable: object) -> None:
    """Write the list as `mh` does."""
    folder = cache / HANDED_FOLDER
    folder.mkdir(parents=True, exist_ok=True)
    given = {
        "version": 1,
        "checked": "2026-12-30T10:00:00Z",
        "photos": [],
        "backups": [],
        "quarantines": [],
        "removable": removable,
    }
    (folder / HANDED_NAME).write_text(json.dumps(given), "utf-8")


def _told(app: HomeApp) -> dict[str, object]:
    """What the page is told."""
    reply = asyncio.run(app.answer(_READ))
    assert reply.status == HTTPStatus.OK
    told: dict[str, object] = json.loads(reply.body)
    return told


def test_the_page_is_told_the_sticks_then_where_one_stands(tmp_path: Path) -> None:
    """No list: no button; the sticks shared; then the drive being removed."""
    app = _app(tmp_path)
    nothing = {"busy": False, "drives": [], "drive": "", "state": ""}
    assert _told(app) == nothing
    _hand(tmp_path / "cache", ["E"])
    assert _told(app) == nothing | {"drives": ["E"]}
    file = app.reports_dir / EJECT_FILE
    file.write_text('{"drive": "E", "state": "released"}', "utf-8")
    assert _told(app) == nothing | {
        "drives": ["E"],
        "drive": "E",
        "state": "released",
    }


@pytest.mark.parametrize(
    ("audit", "words"),
    [
        (AuditPhase.IDLE, TagsPhase.IDLE),
        (AuditPhase.RUNNING, TagsPhase.IDLE),
        (AuditPhase.IDLE, TagsPhase.PREPARING),
        (AuditPhase.IDLE, TagsPhase.RUNNING),
    ],
)
def test_the_page_says_when_it_works_on_the_photos(
    tmp_path: Path, audit: AuditPhase, words: TagsPhase
) -> None:
    """`mh` stops no server that audits or reads words (0787, 0788)."""
    app = replace(
        _app(tmp_path),
        audit=cast("HomeAudit", _State(audit)),
        runs={"/x": cast("HomeTags", _State(words))},
    )
    idle = (audit, words) == (AuditPhase.IDLE, TagsPhase.IDLE)
    assert _told(app)["busy"] is not idle


@pytest.mark.parametrize("text", ["", "{", "[]", '{"drive": "E", "state": "maybe"}'])
def test_a_file_half_written_says_nothing(tmp_path: Path, text: str) -> None:
    """Never an error on the page."""
    assert ejecting(tmp_path) is None
    (tmp_path / EJECT_FILE).write_text(text, "utf-8")
    assert ejecting(tmp_path) is None


def test_a_drive_gone_is_read(tmp_path: Path) -> None:
    """The state that lets the page say *you can remove it*."""
    (tmp_path / EJECT_FILE).write_text('{"drive": "E", "state": "gone"}', "utf-8")
    assert ejecting(tmp_path) == Ejecting(drive="E", state=EjectState.GONE)


def test_the_list_of_an_older_mh_holds_no_stick(tmp_path: Path) -> None:
    """No `removable` in its file, or a list that is none: no button."""
    assert removable_drives(tmp_path) == ()
    _hand(tmp_path, [None])
    assert removable_drives(tmp_path) == ()
    file = tmp_path / HANDED_FOLDER / HANDED_NAME
    given = json.loads(file.read_text("utf-8"))
    del given["removable"]
    file.write_text(json.dumps(given), "utf-8")
    assert removable_drives(tmp_path) == ()


def test_a_phone_is_never_told_the_drives() -> None:
    """The PC's page alone."""
    assert not phone_may(Request("GET", EJECT_PATH, {}, b""))


def test_eject_runs_beside_the_page_without_a_stop(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Quiet: the server ends once `mh` decided it, not to run the step."""
    monkeypatch.setenv(QUIET_VARIABLE, "1")
    words = ("eject", "E:")
    assert runs_quiet(words)
    assert not stoppable(words)
    reply = asyncio.run(keep_step(tmp_path, words, "mh eject E:"))
    assert reply.status == HTTPStatus.OK
    asked = json.loads((tmp_path / WATCH.now).read_text("utf-8"))
    assert (asked["words"], asked["quiet"]) == (["eject", "E:"], True)

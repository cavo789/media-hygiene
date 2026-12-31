"""The page freeing a phone (0248): its folders, its ticks read back, its end.

Real files and a real server: one group per phone folder (0312) and the defaults
(a set-aside never ticked), every tick saved then read back from the disk, a whole
folder in one choice, a forged choice refused, the preview and the original of the
PC's file, the shared picking of `browse` (0314), and "Delete from the phone" giving
`mh` the files ticked as the file on the disk holds them — nothing when the page is
left.
"""

from __future__ import annotations

import asyncio
import json
import queue
import threading
from concurrent.futures import ThreadPoolExecutor
from typing import TYPE_CHECKING, Final

from typer.testing import CliRunner

from media_hygiene.cli.app import build_app
from media_hygiene.errors import PageClosed
from media_hygiene.review import presence
from media_hygiene.review.ending import STOP_PATH
from media_hygiene.review.http import Request, Response
from media_hygiene.review.phone_app import PhoneApp
from media_hygiene.review.phone_file import PHONE_DECISIONS, read_phone_decisions
from media_hygiene.review.phone_session import PhonePages, PhoneSession
from media_hygiene.review.phone_tiles import TileSource
from media_hygiene.review.place import DecisionsPlace
from media_hygiene.services import phone_review
from media_hygiene.services.next_command import LAUNCHER_STEPS_VARIABLE
from media_hygiene.services.phone_free import read_ticked
from media_hygiene.services.phone_journal import phone_run, record_done, record_pending
from media_hygiene.services.phone_opening import PhoneReview, open_phone_session
from media_hygiene.services.phone_plan import PHONE_REVIEW, PhoneCase
from media_hygiene.services.phone_proof import Proof, Proven
from media_hygiene.services.phone_review import serve_phone_review
from tests.support.asset_pages import page_text
from tests.support.cli import point_mounts
from tests.support.pick_pages import PICK_PARTS
from tests.support.review import JSON_HEADERS, PAGE, Call, send_call, serve_app_and_call
from tests.support.runtime import make_runtime
from tests.support.scenes import Shot, write_shot

if TYPE_CHECKING:
    from pathlib import Path

    import pytest

    from media_hygiene.paths.locations import Locations

_DATE: Final = "2025-05-12T17:53:43Z"
_PHONE: Final = "Galaxy A72"
_LIBRARY: Final = "C:\\Photos\\2025\\IMG_1.jpg"


def _line(case: PhoneCase, path: str, *reason: str) -> str:
    """A plan line, as `phone-plan` writes it."""
    return "\t".join((case.value, path, "100", _DATE, *reason))


_PLAN: Final = (
    _line(PhoneCase.LIBRARY, "Camera/IMG_1.jpg", _LIBRARY),
    _line(PhoneCase.NEW, "Camera/IMG_new.jpg"),  # not imported: never shown
    _line(PhoneCase.DESTINATION, "Camera/IMG_2.jpg", "Camera/IMG_2.jpg"),
    _line(
        PhoneCase.SET_ASIDE,
        "Camera/burst.jpg",
        "20260101-120000",
        "purged",
        "2026-01-01T12:00:00+00:00",
        "quarantine-burst",
    ),
)


def _session(locations: Locations, plan: tuple[str, ...] = _PLAN) -> PhoneSession:
    """The page on a plan (the one above), its decisions file in /reports."""
    write_shot(locations.data_dir / "c/Photos/2025/IMG_1.jpg", Shot(7))
    locations.reports_dir.mkdir(parents=True, exist_ok=True)
    runtime = make_runtime(locations)
    files, _skipped = read_ticked(plan)
    target = locations.reports_dir / PHONE_DECISIONS
    place = DecisionsPlace(PHONE_DECISIONS, PHONE_DECISIONS)
    tiles = TileSource(runtime.mapper, locations.data_dir / "c/Photos/Phone/A72")
    session = PhoneSession(PhonePages(_PHONE, files, tiles, (target, place)))
    session.save()
    return session


def _tick(*choices: tuple[int, bool]) -> Call:
    """`POST /api/phone`, as the page sends it."""
    body = {"choices": [{"file": file, "ticked": on} for file, on in choices]}
    return Call("POST", "/api/phone", json.dumps(body).encode(), JSON_HEADERS)


def _free() -> Call:
    """`POST /api/free`: "Delete from the phone"."""
    return Call("POST", "/api/free", b"{}", JSON_HEADERS)


def test_the_page_ticks_the_pc_s_files_never_a_set_aside(locations: Locations) -> None:
    """Library and import ticked for the user; set aside unticked, its warning shown."""
    state = _session(locations).state()
    assert [reason.case for reason in state.reasons] == [
        PhoneCase.LIBRARY,
        PhoneCase.DESTINATION,
        PhoneCase.SET_ASIDE,
    ]
    assert [tile.case for tile in state.tiles] == [
        PhoneCase.LIBRARY,
        PhoneCase.DESTINATION,
        PhoneCase.SET_ASIDE,
    ]
    assert [(tile.name, tile.ticked) for tile in state.tiles] == [
        ("IMG_1.jpg", True),
        ("IMG_2.jpg", True),
        ("burst.jpg", False),
    ]
    aside = state.tiles[2]
    assert "lost for good" in aside.warning
    assert aside.preview == ""  # a generic tile
    assert state.tiles[0].held == _LIBRARY
    assert state.tiles[0].preview.startswith("preview/")
    assert state.tiles[0].original.endswith(".jpg")
    assert aside.original == ""
    saved, _stamp = read_phone_decisions(locations.reports_dir / PHONE_DECISIONS)
    assert [(c.path, c.ticked) for c in saved.files] == [
        ("Camera/IMG_1.jpg", True),
        ("Camera/IMG_2.jpg", True),
        ("Camera/burst.jpg", False),
    ]


def test_each_tick_is_saved_read_back_and_a_forged_one_refused(
    locations: Locations,
) -> None:
    """The answer is the file read back; a file the page does not show: 422."""
    session = _session(locations)
    page, state, ticked, held, forged, empty, other = serve_app_and_call(
        lambda pool: PhoneApp(session, PAGE, pool),
        [
            Call("GET", "/"),
            Call("GET", "/api/state"),
            _tick((0, False), (2, True)),
            Call("GET", "/api/file"),
            _tick((7, True)),
            Call("POST", "/api/phone", b'{"choices": []}', JSON_HEADERS),
            Call("POST", "/api/phone", b"{}", ("Host: example.com", *JSON_HEADERS[1:])),
        ],
    )
    assert (page.status, len(json.loads(state.body)["tiles"])) == (200, 3)
    reply = json.loads(ticked.body)
    assert (reply["ticked"], reply["bytes"], reply["total"]) == (2, 200, 3)
    assert reply["file"]["ticked"] == [1, 2]
    assert json.loads(held.body)["ticked"] == [1, 2]
    assert (forged.status, empty.status, other.status) == (422, 400, 403)
    assert session.ticked_lines() == (_PLAN[2], _PLAN[3])


def test_the_preview_shows_the_library_s_file(locations: Locations) -> None:
    """The tile of a file the library holds: a JPEG of the PC's file."""
    session = _session(locations)
    path = f"/{session.state().tiles[0].preview}"
    (shown,) = serve_app_and_call(
        lambda pool: PhoneApp(session, PAGE, pool), [Call("GET", path)]
    )
    assert shown.status == 200
    assert shown.body.startswith(b"\xff\xd8")


def test_a_burst_of_previews_all_answered(locations: Locations) -> None:
    """0313: every tile's picture asked at once, as a scrolled page does: all shown."""
    folder = "Vacances"
    names = [f"{folder}/{rank}.jpg" for rank in range(40)]
    for rank, name in enumerate(names):
        write_shot(locations.data_dir / "c/Photos/Phone/A72" / name, Shot(rank))
    plan = tuple(_line(PhoneCase.DESTINATION, name, name) for name in names)
    session = _session(locations, plan)
    app = PhoneApp(session, PAGE, ThreadPoolExecutor(2))

    async def burst() -> list[Response]:
        paths = [f"/{tile.preview}".partition("?")[0] for tile in session.state().tiles]
        local = {"host": "127.0.0.1"}
        return await asyncio.gather(
            *(app.handle(Request("GET", path, local)) for path in paths)
        )

    with app.executor:
        shown = asyncio.run(burst())
    assert [reply.status for reply in shown] == [200] * len(names)
    assert all(reply.body.startswith(b"\xff\xd8") for reply in shown)


def test_delete_needs_a_tick_and_the_file_read_back(locations: Locations) -> None:
    """Nothing ticked: "Delete" refused, every time; the page goes on."""
    session = _session(locations)
    none, refused, freed = serve_app_and_call(
        lambda pool: PhoneApp(session, PAGE, pool),
        [_tick((0, False), (1, False)), _free(), _free()],
    )
    assert json.loads(none.body)["ticked"] == 0
    assert refused.status == 422
    assert "Nothing is ticked" in json.loads(refused.body)["error"]
    assert freed.status == 422
    assert not session.freeing
    assert not session.ticked_lines()


def _serve(
    locations: Locations, monkeypatch: pytest.MonkeyPatch
) -> tuple[threading.Thread, int, list[tuple[str, ...]]]:
    """Run `serve_phone_review` in a thread; its port, and where its result lands."""
    write_shot(locations.data_dir / "c/Photos/2025/IMG_1.jpg", Shot(7))
    runtime = make_runtime(locations)
    ports: queue.Queue[int] = queue.Queue()

    def told(port: int) -> str:
        ports.put(port)
        return f"http://127.0.0.1:{port}/"

    monkeypatch.setattr(phone_review, "page_url", told)
    files, _skipped = read_ticked(_PLAN)
    results: list[tuple[str, ...]] = []
    thread = threading.Thread(
        target=lambda: results.append(
            serve_phone_review(runtime, PhoneReview(_PHONE, files, None, 0))
        )
    )
    thread.start()
    return thread, ports.get(timeout=10), results


def test_delete_from_the_phone_ends_the_page_with_the_files_ticked(
    locations: Locations, monkeypatch: pytest.MonkeyPatch
) -> None:
    """On Delete the page ends, `mh` gets the lines the file on the disk holds."""
    thread, port, results = _serve(locations, monkeypatch)
    page = asyncio.run(send_call(port, Call("GET", "/")))
    assert b'"api/free"' in page.body  # relative: the same under /phone/ (0694)
    freed = asyncio.run(send_call(port, _free()))
    thread.join(timeout=10)
    assert freed.status == 200
    assert results == [(_PLAN[0], _PLAN[2])]


def test_leaving_the_page_deletes_nothing(
    locations: Locations, monkeypatch: pytest.MonkeyPatch
) -> None:
    """On Leave everything the page ends, no line for `mh`."""
    thread, port, results = _serve(locations, monkeypatch)
    asyncio.run(send_call(port, Call("POST", "/api/stop", b"{}", JSON_HEADERS)))
    thread.join(timeout=10)
    assert results == [()]


def test_phone_review_without_a_file_the_pc_holds_serves_nothing(
    locations: Locations, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    """Only new files: no page, nothing printed."""
    point_mounts(locations, monkeypatch)
    result = CliRunner().invoke(
        build_app(),
        [PHONE_REVIEW, "--phone", _PHONE],
        input=_line(PhoneCase.NEW, "a.jpg") + "\n",
        catch_exceptions=False,
    )
    assert result.exit_code == 0, result.output
    assert result.stdout == ""
    assert "nothing to free" in result.stderr
    assert not (tmp_path / "reports" / PHONE_DECISIONS).exists()


_RUN: Final = "20260301-120000"


def _aside_session(locations: Locations, where: str) -> PhoneSession:
    """The page on one file set aside by `_RUN`, still in its quarantine (0256)."""
    locations.reports_dir.mkdir(parents=True, exist_ok=True)
    runtime = make_runtime(locations)
    line = _line(
        PhoneCase.SET_ASIDE,
        "Camera/burst_2.jpg",
        _RUN,
        "quarantine",
        "2026-03-01T12:00:00+00:00",
        "quarantine-burst",
        where,
        "",
    )
    files, _skipped = read_ticked((line,))
    target = locations.reports_dir / PHONE_DECISIONS
    place = DecisionsPlace(PHONE_DECISIONS, PHONE_DECISIONS)
    tiles = TileSource(runtime.mapper, None, (locations.quarantine_dir,))
    session = PhoneSession(PhonePages(_PHONE, files, tiles, (target, place)))
    session.save()
    return session


def test_a_set_aside_tile_shows_its_quarantine_copy(locations: Locations) -> None:
    """Its run's quarantine still holds it: the tile is the photo, read-only."""
    copy = locations.quarantine_dir / _RUN / "c" / "Photos" / "burst_2.jpg"
    write_shot(copy, Shot(3))
    before = copy.read_bytes()
    session = _aside_session(locations, "C:\\Photos\\burst_2.jpg")
    tile = session.state().tiles[0]
    assert "still recoverable with mh undo" in tile.warning
    assert tile.preview.startswith("preview/")
    (shown,) = serve_app_and_call(
        lambda pool: PhoneApp(session, PAGE, pool), [Call("GET", f"/{tile.preview}")]
    )
    assert shown.status == 200
    assert shown.body.startswith(b"\xff\xd8")
    assert copy.read_bytes() == before


def test_a_set_aside_tile_never_leaves_the_quarantine(
    locations: Locations, tmp_path: Path
) -> None:
    """A link in the quarantine pointing out of it, a copy gone: a generic tile."""
    outside = tmp_path / "elsewhere.jpg"
    write_shot(outside, Shot(4))
    link = locations.quarantine_dir / _RUN / "c" / "Photos" / "burst_2.jpg"
    link.parent.mkdir(parents=True)
    link.symlink_to(outside)
    assert (
        _aside_session(locations, "C:\\Photos\\burst_2.jpg").state().tiles[0].preview
        == ""
    )
    link.unlink()
    assert (
        _aside_session(locations, "C:\\Photos\\burst_2.jpg").state().tiles[0].preview
        == ""
    )
    assert _aside_session(locations, "").state().tiles[0].preview == ""


_FOLDERS: Final = (
    _line(PhoneCase.LIBRARY, "WhatsApp/a.jpg", _LIBRARY),
    _line(PhoneCase.LIBRARY, "Camera/b.jpg", _LIBRARY),
    _line(PhoneCase.SET_ASIDE, "surricate/c.jpg", "20260101-120000", "purged"),
    _line(PhoneCase.LIBRARY, "surricate/d.jpg", _LIBRARY),
    _line(PhoneCase.LIBRARY, "e.jpg", _LIBRARY),
)


def test_the_page_groups_the_files_by_the_phone_s_folders(locations: Locations) -> None:
    """One group per folder, in name order (case aside); the set-aside counted apart."""
    groups = _session(locations, _FOLDERS).state().groups
    assert [(g.folder, g.files, g.aside) for g in groups] == [
        ("", (4,), 0),  # DCIM itself
        ("Camera", (1,), 0),
        ("surricate", (2, 3), 1),
        ("WhatsApp", (0,), 0),
    ]


def test_a_whole_folder_unticked_in_one_choice(locations: Locations) -> None:
    """The folder's box (or a rectangle) sends every file of it at once, read back."""
    session = _session(locations, _FOLDERS)
    (ticked,) = serve_app_and_call(
        lambda pool: PhoneApp(session, PAGE, pool), [_tick((2, False), (3, False))]
    )
    assert json.loads(ticked.body)["file"]["ticked"] == [0, 1, 4]
    saved, _stamp = read_phone_decisions(locations.reports_dir / PHONE_DECISIONS)
    assert [c.path for c in saved.files if c.ticked] == [
        "WhatsApp/a.jpg",
        "Camera/b.jpg",
        "e.jpg",
    ]


def test_the_large_view_shows_the_pc_s_original(locations: Locations) -> None:
    """`/original/` answers for a phone file's key: the PC's file, untouched."""
    session = _session(locations)
    tile = session.state().tiles[0]
    (shown,) = serve_app_and_call(
        lambda pool: PhoneApp(session, PAGE, pool), [Call("GET", f"/{tile.original}")]
    )
    assert shown.status == 200
    assert shown.body == (locations.data_dir / "c/Photos/2025/IMG_1.jpg").read_bytes()


def test_the_page_picks_as_browse_does_without_a_delete_key(
    locations: Locations, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The shared grid, once; its keys listed, but no Delete: the red button deletes."""
    thread, port, _results = _serve(locations, monkeypatch)
    page = page_text(asyncio.run(send_call(port, Call("GET", "/"))).body)
    asyncio.run(send_call(port, Call("POST", "/api/stop", b"{}", JSON_HEADERS)))
    thread.join(timeout=10)
    for part in PICK_PARTS:
        assert page.count(part) == 1, part
    assert page.count('"use strict";') == 1
    keys = page.split('id="keys"')[1].split("</section>")[0]
    assert "<kbd>Delete</kbd>" not in keys
    assert "every file of the page" in keys
    assert "deleteKeySets = false;" in page
    assert "delete VIEWER_KEYS.Delete;" in page


def test_a_tick_through_the_real_server_is_saved_and_read_back(
    locations: Locations, monkeypatch: pytest.MonkeyPatch
) -> None:
    """0331: `POST /api/phone` reaches the page through its door, never a 405."""
    thread, port, results = _serve(locations, monkeypatch)
    ticked = asyncio.run(send_call(port, _tick((0, False))))
    held = asyncio.run(send_call(port, Call("GET", "/api/file")))
    asyncio.run(send_call(port, Call("POST", "/api/stop", b"{}", JSON_HEADERS)))
    thread.join(timeout=10)
    assert ticked.status == 200
    assert json.loads(ticked.body)["file"]["ticked"] == [1]
    assert json.loads(held.body)["ticked"] == [1]
    saved, _stamp = read_phone_decisions(locations.reports_dir / PHONE_DECISIONS)
    assert [c.path for c in saved.files if c.ticked] == ["Camera/IMG_2.jpg"]
    assert results == [()]


def test_the_page_says_it_is_alive_or_its_server_ends_under_it(
    locations: Locations, monkeypatch: pytest.MonkeyPatch
) -> None:
    """0331's cause: a tab that left (the home page's, reloaded), then silence.

    The server ends as Leave everything (nothing printed for `mh`): the page must
    speak itself, through the fragment every page includes.
    """
    monkeypatch.setattr(presence, "LEAVING_GRACE_SECONDS", 0.05)
    thread, port, results = _serve(locations, monkeypatch)
    page = page_text(asyncio.run(send_call(port, Call("GET", "/"))).body)
    leaving = Call("POST", presence.PRESENCE_PATH, b'{"leaving": true}', JSON_HEADERS)
    asyncio.run(send_call(port, leaving))
    thread.join(timeout=10)
    assert not thread.is_alive()
    assert results == [()]
    assert presence.PRESENCE_PATH in page
    assert 'addEventListener("pagehide"' in page


def test_from_home_the_way_back_ends_the_page_deleting_nothing(
    locations: Locations, monkeypatch: pytest.MonkeyPatch
) -> None:
    """0332: the link posts `/api/stop`, as Leave everything: nothing printed."""
    monkeypatch.setenv(LAUNCHER_STEPS_VARIABLE, "1")
    thread, port, results = _serve(locations, monkeypatch)
    page = page_text(asyncio.run(send_call(port, Call("GET", "/"))).body)
    stopped = asyncio.run(send_call(port, Call("POST", STOP_PATH, b"{}", JSON_HEADERS)))
    thread.join(timeout=10)
    assert page.count('id="homeLink"') == 1
    assert stopped.status == 200
    assert results == [()]


def test_from_home_a_closed_tab_ends_the_loop_of_mh(
    locations: Locations, monkeypatch: pytest.MonkeyPatch
) -> None:
    """0332: as on every page opened from home, never the home page again unseen."""
    monkeypatch.setenv(LAUNCHER_STEPS_VARIABLE, "1")
    monkeypatch.setattr(presence, "LEAVING_GRACE_SECONDS", 0.05)
    write_shot(locations.data_dir / "c/Photos/2025/IMG_1.jpg", Shot(7))
    runtime = make_runtime(locations)
    ports: queue.Queue[int] = queue.Queue()

    def told(port: int) -> str:
        ports.put(port)
        return ""

    monkeypatch.setattr(phone_review, "page_url", told)
    files, _skipped = read_ticked(_PLAN)
    ended: list[BaseException] = []

    def serve() -> None:
        try:
            serve_phone_review(runtime, PhoneReview(_PHONE, files, None, 0))
        except PageClosed as closed:
            ended.append(closed)

    thread = threading.Thread(target=serve)
    thread.start()
    leaving = Call("POST", presence.PRESENCE_PATH, b'{"leaving": true}', JSON_HEADERS)
    asyncio.run(send_call(ports.get(timeout=10), leaving))
    thread.join(timeout=10)
    assert len(ended) == 1


def test_after_delete_the_tab_follows_the_address_whatever_mh(
    locations: Locations, monkeypatch: pytest.MonkeyPatch
) -> None:
    """0338: without the relay (an older mh), the page still watches its address."""
    thread, port, _ = _serve(locations, monkeypatch)
    page = page_text(asyncio.run(send_call(port, Call("GET", "/"))).body)
    asyncio.run(send_call(port, Call("POST", STOP_PATH, b"{}", JSON_HEADERS)))
    thread.join(timeout=10)
    assert 'id="homeLink"' not in page
    follow = page[page.index("function waiting(") :]
    assert "follow(run, text, minutes);" in page
    assert 'window.location.replace("/")' in follow
    assert "seenGone = true" in follow
    assert "TEXTS.elapsed" in follow
    assert "TEXTS.console" in follow
    assert "min gone by, of about" in page


def _state(app_session: PhoneSession) -> dict[str, object]:
    """`GET /api/state`, as the page reads it."""
    (state,) = serve_app_and_call(
        lambda pool: PhoneApp(app_session, PAGE, pool), [Call("GET", "/api/state")]
    )
    read: dict[str, object] = json.loads(state.body)
    return read


def _deleted(locations: Locations, *lines: str, done: int) -> str:
    """The journal of a round: every file proven, the first `done` seen gone."""
    files, _skipped = read_ticked(lines)
    run = phone_run(locations.journal_dir, None, _PHONE)
    proofs = [Proof(each.file, "0" * 64, Proven.LIBRARY, "x") for each in files]
    record_pending(run, proofs)
    record_done(run, [each.file.path.as_posix() for each in files[:done]])
    return run.run_id


def _round(
    locations: Locations, plan: tuple[str, ...], run: str | None
) -> PhoneSession:
    """The page on what the phone lists now, after the round of `run`."""
    files, _skipped = read_ticked(plan)
    review = PhoneReview(_PHONE, files, after=run)
    return open_phone_session(make_runtime(locations), review).session


_ROUNDS: Final = (
    _line(PhoneCase.LIBRARY, "Camera/a.jpg", "C:\\a.jpg"),
    _line(PhoneCase.LIBRARY, "Camera/b.jpg", "C:\\b.jpg"),
    _line(PhoneCase.LIBRARY, "Camera/c.jpg", "C:\\c.jpg"),
    _line(PhoneCase.SET_ASIDE, "Camera/d.jpg", "20260101-120000", "purged"),
)


def test_the_second_round_holds_what_is_left_its_ticks_kept(
    locations: Locations,
) -> None:
    """0729: a deleted, b kept by its proof; c stays unticked, d stays ticked."""
    first = _round(locations, _ROUNDS, None)
    assert _state(first)["round"] is None
    first.decide({2: False, 3: True})
    run = _deleted(locations, _ROUNDS[0], _ROUNDS[3], done=1)
    second = _round(locations, _ROUNDS[1:], run)
    state = second.state()
    assert [(tile.name, tile.ticked) for tile in state.tiles] == [
        ("b.jpg", True),
        ("c.jpg", False),
        ("d.jpg", True),
    ]
    assert _state(second)["round"] == {
        "deleted": 1,
        "freed": 100,
        "stay": 2,
        "elsewhere": 0,
    }
    # Saved at once, read back: what Delete would hand to `mh` now.
    assert second.ticked_lines() == (_ROUNDS[1], _ROUNDS[3])


def test_a_folder_renamed_on_the_phone_falls_back_to_the_defaults(
    locations: Locations,
) -> None:
    """Ticks are kept by the phone's path: another path, the case decides again."""
    first = _round(locations, _ROUNDS, None)
    first.decide({2: False, 3: True})
    renamed = tuple(line.replace("Camera/", "Beach/") for line in _ROUNDS)
    ticked = [tile.ticked for tile in _round(locations, renamed, "").state().tiles]
    assert ticked == [True, True, True, False]


def test_a_file_set_aside_since_is_never_ticked_by_the_last_round(
    locations: Locations,
) -> None:
    """Ticked as a library file, then set aside: its warning must be read first."""
    _round(locations, _ROUNDS, None)
    aside = _line(PhoneCase.SET_ASIDE, "Camera/a.jpg", "20260101-120000", "purged")
    assert not _round(locations, (aside,), "").state().tiles[0].ticked


def test_what_the_phone_still_lists_is_never_said_deleted(
    locations: Locations,
) -> None:
    """The journal says gone, the listing says there: there; one in neither: said."""
    _round(locations, _ROUNDS[:3], None)
    run = _deleted(locations, *_ROUNDS[:2], done=2)
    said = _round(locations, _ROUNDS[:1], run).state().round
    assert said is not None
    assert (said.deleted, said.stay, said.elsewhere) == (1, 1, 1)


def test_another_phone_s_decisions_say_nothing_of_this_one(
    locations: Locations,
) -> None:
    """Neither its ticks nor its counts."""
    _round(locations, _ROUNDS, None).decide({0: False})
    target = locations.reports_dir / PHONE_DECISIONS
    target.write_text(target.read_text("utf-8").replace(_PHONE, "iPhone"), "utf-8")
    state = _round(locations, _ROUNDS, "").state()
    assert state.round is None
    assert state.tiles[0].ticked

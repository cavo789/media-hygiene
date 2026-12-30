"""`home`: the home page shows `status` and `mh menu`, and ends with the step chosen."""

from __future__ import annotations

import asyncio
import json
from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
from functools import partial
from typing import TYPE_CHECKING

import pytest
import typer

from media_hygiene.cli.context import user_errors
from media_hygiene.cli.home_audit import page_audit
from media_hygiene.cli.home_state import home_state
from media_hygiene.cli.menu_steps import build_menu, choice_lines
from media_hygiene.cli.status_view import status_lines
from media_hygiene.constants import ExitCode
from media_hygiene.errors import PageClosed
from media_hygiene.review import presence
from media_hygiene.review.app import DECIDE_PATH, FILE_PATH, ReviewApp
from media_hygiene.review.ending import (
    STOP_PATH,
    Ending,
    EndingDoor,
    run_server,
    serve_until_ended,
)
from media_hygiene.review.going_home import STOPPED
from media_hygiene.review.home_app import HomeApp
from media_hygiene.review.home_fields import STEP_FILE_NAME
from media_hygiene.review.home_views import FIELDS_STEP, STEP_EXIT_BASE
from media_hygiene.review.presence import Presence
from media_hygiene.review.step_watch import STEP_PATH
from media_hygiene.services import home
from media_hygiene.services.home import home_page
from media_hygiene.services.home_audit import HomeAudit
from media_hygiene.services.home_launch import launcher_relays_steps
from media_hygiene.services.next_command import LAUNCHER_STEPS_VARIABLE
from media_hygiene.services.review_file import review_page
from media_hygiene.services.status import read_status
from tests.support.asset_pages import page_text
from tests.support.cli import run
from tests.support.review import (
    JSON_HEADERS,
    PAGE,
    Call,
    Reply,
    review_session,
    send_call,
    write_burst,
)
from tests.support.runtime import make_runtime

if TYPE_CHECKING:
    from collections.abc import Callable, Sequence

    from typer.testing import CliRunner

    from media_hygiene.paths.locations import Locations
    from media_hygiene.review.ending import Handling
    from media_hygiene.services.runtime import Runtime


def audited(cli: CliRunner, locations: Locations) -> Runtime:
    """Audit the demo tree, as the user would, then build a runtime on its folders."""
    assert run(cli, "audit").exit_code == 0
    return make_runtime(locations)


def serve(
    make: Callable[[Ending], Handling], calls: Sequence[Call]
) -> tuple[list[Reply], int | None]:
    """Serve a page, send each call, then tell how the server ended.

    Returns:
        The replies, and the exit code the page asked for (None: still serving).
    """

    async def scenario() -> tuple[list[Reply], int | None]:
        ending = Ending()
        ports: asyncio.Queue[int] = asyncio.Queue()
        door = EndingDoor(make(ending), ending)
        server = asyncio.create_task(serve_until_ended(door, 0, ports.put_nowait))
        port = await ports.get()
        replies = [await send_call(port, call) for call in calls]
        try:
            code: int | None = await asyncio.wait_for(asyncio.shield(server), 2)
        except TimeoutError:
            server.cancel()
            code = None
        return replies, code

    return asyncio.run(scenario())


def step(number: int, command: str, headers: tuple[str, ...] = JSON_HEADERS) -> Call:
    """`POST /api/step`, as the page sends it."""
    body = json.dumps({"number": number, "command": command}).encode()
    return Call("POST", STEP_PATH, body, headers)


def home_app(
    runtime: Runtime, *, relays_steps: bool = True, relays_fields: bool = False
) -> Callable[[Ending], HomeApp]:
    """Build the home page's app on a runtime, its launcher running steps or not."""
    state = partial(home_state, runtime)
    audit = HomeAudit(page_audit(runtime))
    return lambda ending: HomeApp(
        home_page(relays_steps=relays_steps),
        state,
        runtime.locations.reports_dir,
        ending,
        audit,
        Presence(ending, STOPPED),
        relays_steps=relays_steps,
        relays_fields=relays_fields,
    )


def test_the_state_is_what_status_and_the_menu_say(
    cli: CliRunner, locations: Locations
) -> None:
    """The lines of `status`, the steps of `mh menu` with their numbers, the reports."""
    runtime = audited(cli, locations)
    state = home_state(runtime)
    status = read_status(runtime)
    assert state.lines == status_lines(status)
    menu = build_menu(status, runtime.settings.clean.purge_hint_days)
    page = replace(menu, steps=tuple(line for line in menu.steps if line.step.web))
    numbered = {
        f"{action.number}\t{action.command}"
        for action in state.actions
        if action.number
    }
    assert numbered == {
        f"{number}\tmh {command}"
        for number, _tab, command in (
            line.partition("\t") for line in choice_lines(page)
        )
        if number != "0"
    }
    assert state.proposed is not None
    assert menu.proposed is not None
    assert state.proposed.command == f"mh {menu.proposed.command}"
    assert [report.label for report in state.reports] == ["Last audit"]
    assert state.index == "/reports/index.html"


def test_a_step_ends_the_server_with_100_plus_its_number(
    cli: CliRunner, locations: Locations
) -> None:
    """The step's button ends the server with `STEP_EXIT_BASE + n`; stale menu: no."""
    runtime = audited(cli, locations)
    proposed = home_state(runtime).proposed
    assert proposed is not None
    replies, code = serve(
        home_app(runtime),
        [
            step(proposed.number, "mh purge 20010101-000000"),
            step(proposed.number, proposed.command),
        ],
    )
    stale, chosen = replies
    assert stale.status == 409
    assert "changed" in str(stale.json())
    assert chosen.status == 200
    assert chosen.json() == {"number": proposed.number, "command": proposed.command}
    assert code == STEP_EXIT_BASE + proposed.number


def test_an_mh_reading_the_one_shot_file_gets_the_step_s_words(
    cli: CliRunner, locations: Locations
) -> None:
    """No `mh menu` container after a click (0354): the words in the file, fields code.

    The `mh` that reads the file runs them at once; before, it ran `mh menu` in a
    container of its own to learn step `n`: 2.1 to 2.5 s per click on Windows.
    """
    runtime = audited(cli, locations)
    proposed = home_state(runtime).proposed
    assert proposed is not None
    replies, code = serve(
        home_app(runtime, relays_fields=True),
        [step(proposed.number, proposed.command)],
    )
    assert replies[0].json() == {
        "number": proposed.number,
        "command": proposed.command,
    }
    assert code == STEP_EXIT_BASE + FIELDS_STEP
    written = json.loads((locations.reports_dir / STEP_FILE_NAME).read_text("utf-8"))
    assert written == {"words": proposed.command.split()[1:]}


def test_a_reports_folder_not_writable_falls_back_on_the_step_s_number(
    cli: CliRunner, locations: Locations
) -> None:
    """The file cannot be written: the server ends with `STEP_EXIT_BASE + n`."""
    runtime = audited(cli, locations)
    proposed = home_state(runtime).proposed
    assert proposed is not None
    (locations.reports_dir / STEP_FILE_NAME).mkdir()  # a folder in the file's place
    replies, code = serve(
        home_app(runtime, relays_fields=True),
        [step(proposed.number, proposed.command)],
    )
    assert replies[0].status == 200
    assert code == STEP_EXIT_BASE + proposed.number


def test_without_a_launcher_that_runs_steps_the_page_keeps_serving(
    cli: CliRunner, locations: Locations
) -> None:
    """An `mh` that does not relay `STEP_EXIT_BASE + n`: step refused, the server stays.

    The maintainer's `mh` (before TODO 0210) lost the code: the page ended and nothing
    ran. Without the variable, a button copies its command instead of posting it.
    """
    runtime = audited(cli, locations)
    proposed = home_state(runtime).proposed
    assert proposed is not None
    replies, code = serve(
        home_app(runtime, relays_steps=False),
        [Call("GET", "/"), step(proposed.number, proposed.command)],
    )
    page, refused = replies
    assert "const RELAYS = false;" in page_text(page.body)
    assert b'id="copyBox"' in page.body
    assert refused.status == 409
    assert "type the command" in str(refused.json())
    assert code is None


def test_the_launcher_variable_says_whether_steps_run(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """`MEDIA_HYGIENE_LAUNCHER_STEPS`, set by `mh`, is the one signal; not carried."""
    monkeypatch.delenv(LAUNCHER_STEPS_VARIABLE, raising=False)
    assert not launcher_relays_steps()
    assert "const RELAYS = false;" in page_text(home_page())
    monkeypatch.setenv(LAUNCHER_STEPS_VARIABLE, "1")
    assert LAUNCHER_STEPS_VARIABLE == "MEDIA_HYGIENE_LAUNCHER_STEPS"
    assert launcher_relays_steps()
    assert "const RELAYS = true;" in page_text(home_page(relays_steps=True))


def test_every_step_button_sends_the_step_it_shows(
    cli: CliRunner, locations: Locations
) -> None:
    """Each numbered step, and the proposed one, is accepted with its own command.

    The page sends the number and command of the button clicked, the server runs only
    the pair its state agrees with: whatever button, the step run is the one shown.
    """
    runtime = audited(cli, locations)
    state = home_state(runtime)
    shown = [(item.number, item.command) for item in state.actions if item.number]
    assert len({number for number, _command in shown}) == len(shown)
    assert state.proposed is not None
    assert (state.proposed.number, state.proposed.command) in shown
    for number, command in shown:
        assert state.command_of(number) == command


def test_the_page_its_state_and_the_reports_are_served(
    cli: CliRunner, locations: Locations
) -> None:
    """The page, its state and a report; nothing outside the reports."""
    runtime = audited(cli, locations)
    state = home_state(runtime)
    assert state.reports
    replies, code = serve(
        home_app(runtime),
        [
            Call("GET", "/"),
            Call("GET", "/api/state"),
            Call("GET", state.reports[0].url),
            Call("GET", "/reports/"),
            Call("GET", "/reports/%2e%2e/config/config.toml"),
            Call("GET", "/reports/nothing.html"),
            Call("GET", "/nowhere"),
            Call("POST", "/", b"{}", JSON_HEADERS),
        ],
    )
    page, served, report, index, outside, missing, nowhere, post = replies
    assert code is None
    assert page.status == 200
    assert b"/api/step" in page.body
    assert served.json() == json.loads(state.model_dump_json())
    assert report.status == 200
    assert b"mh-shell-side" in report.body  # in the home page's frame (0639)
    assert report.headers["content-type"].startswith("text/html")
    assert index.status == 200
    assert (outside.status, missing.status, nowhere.status) == (404, 404, 404)
    assert post.status == 405


def test_another_host_and_a_form_are_refused(
    cli: CliRunner, locations: Locations
) -> None:
    """A page of another site can neither read the page, choose a step nor stop it."""
    runtime = audited(cli, locations)
    proposed = home_state(runtime).proposed
    assert proposed is not None
    form = ("Host: 127.0.0.1", "Content-Type: application/x-www-form-urlencoded")
    replies, code = serve(
        home_app(runtime),
        [
            Call("GET", "/", headers=("Host: evil.example",)),
            step(
                proposed.number,
                proposed.command,
                ("Host: evil.example", *JSON_HEADERS[1:]),
            ),
            step(proposed.number, proposed.command, form),
            Call("POST", STOP_PATH, b"{}", ("Host: evil.example", *JSON_HEADERS[1:])),
            Call("POST", STOP_PATH, b"{}", form),
            Call("GET", STOP_PATH),
        ],
    )
    assert [reply.status for reply in replies] == [403, 403, 415, 403, 415, 405]
    assert code is None


@pytest.mark.usefixtures("cli")
def test_stop_ends_any_page_with_0(locations: Locations) -> None:
    """`POST /api/stop`, the "⌂ Home" link of every page, ends its server with 0."""
    write_burst(locations.data_dir)
    session = review_session(locations)

    async def scenario() -> tuple[Reply, int]:
        with ThreadPoolExecutor(1) as executor:
            ports: asyncio.Queue[int] = asyncio.Queue()
            app = ReviewApp(session, PAGE, executor)
            server = asyncio.create_task(run_server(app, 0, ports.put_nowait))
            port = await ports.get()
            reply = await send_call(port, Call("POST", STOP_PATH, b"{}", JSON_HEADERS))
            return reply, await asyncio.wait_for(server, 2)

    reply, code = asyncio.run(scenario())
    assert reply.status == 200
    assert reply.json() == {"stopped": True}
    assert code == 0


def test_every_page_links_home(
    cli: CliRunner, locations: Locations, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Opened from home, the review carries "Back to the home page", posting to stop."""
    monkeypatch.setenv(LAUNCHER_STEPS_VARIABLE, "1")
    audited(cli, locations)
    write_burst(locations.data_dir)
    session = review_session(locations)
    page = review_page("review.html.j2", session.place, (DECIDE_PATH, FILE_PATH))
    assert b'id="homeLink"' in page
    assert STOP_PATH in page_text(page)


def test_the_command_exits_with_the_step_chosen(
    cli: CliRunner, locations: Locations, monkeypatch: pytest.MonkeyPatch
) -> None:
    """`home` exits with `STEP_EXIT_BASE + n`, names the step; closed, with 0."""
    audited(cli, locations)
    proposed = home_state(make_runtime(locations)).proposed
    assert proposed is not None
    monkeypatch.setattr(
        home,
        "serve_home",
        lambda _runtime, _state, _port: STEP_EXIT_BASE + proposed.number,
    )
    result = run(cli, "home")
    assert result.exit_code == STEP_EXIT_BASE + proposed.number
    assert proposed.command in result.output
    monkeypatch.setattr(home, "serve_home", lambda _runtime, _state, _port: 0)
    closed = run(cli, "home")
    assert closed.exit_code == 0
    assert "Home page closed" in closed.output
    # Its tab closed: the code `mh` reads to close the icon's window (0262).
    code = int(ExitCode.PAGE_CLOSED)
    monkeypatch.setattr(home, "serve_home", lambda _runtime, _state, _port: code)
    gone = run(cli, "home")
    assert gone.exit_code == code
    assert "tab was closed" in gone.output
    # Another network than home opened: the code `mh` reads to open it (0685).
    for code in (ExitCode.LAN_ONCE, ExitCode.LAN_PAIRED, ExitCode.LAN_HOME):
        monkeypatch.setattr(home, "serve_home", lambda _r, _s, _p, code=code: code)
        assert run(cli, "home").exit_code == code


_KEEP_OPEN = (
    "Keep this window open (minimised is fine): closing it stops Media Hygiene."
)


def _home_said(cli: CliRunner, monkeypatch: pytest.MonkeyPatch) -> str:
    """What `home` prints when its page is ready, then Ctrl+C, on one line."""

    async def ready_then_stop(
        _app: object, _port: int, ready: Callable[[int], None]
    ) -> int:
        ready(8088)
        raise KeyboardInterrupt

    monkeypatch.setattr(home, "serve_until_ended", ready_then_stop)
    return " ".join(run(cli, "home").output.split())


def test_the_window_of_mh_says_it_must_stay_open(
    cli: CliRunner, locations: Locations, monkeypatch: pytest.MonkeyPatch
) -> None:
    """0284: `mh` alone (the shortcut's minimised window) says why to keep it open."""
    audited(cli, locations)
    monkeypatch.setenv(LAUNCHER_STEPS_VARIABLE, "1")
    said = _home_said(cli, monkeypatch)
    assert "Home page ready" in said
    assert _KEEP_OPEN in said


def test_home_typed_alone_does_not_say_it(
    cli: CliRunner, locations: Locations, monkeypatch: pytest.MonkeyPatch
) -> None:
    """`mh home` or `docker run`: no window of a shortcut to keep, nothing said."""
    audited(cli, locations)
    monkeypatch.delenv(LAUNCHER_STEPS_VARIABLE, raising=False)
    said = _home_said(cli, monkeypatch)
    assert "Home page ready" in said
    assert _KEEP_OPEN not in said


def test_a_closed_tab_or_a_stop_ends_home_with_0(
    cli: CliRunner, locations: Locations, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The tab said it leaves and none came back, or a stop: home ends with 0 (0261)."""
    monkeypatch.setattr(presence, "LEAVING_GRACE_SECONDS", 0.05)
    runtime = audited(cli, locations)
    page = page_text(home_page(relays_steps=True))
    assert 'data-act="quit"' not in page
    assert presence.PRESENCE_PATH in page
    assert STOP_PATH in page
    leaving = Call("POST", presence.PRESENCE_PATH, b'{"leaving": true}', JSON_HEADERS)
    replies, code = serve(home_app(runtime), [leaving])
    assert replies[0].status == 200
    assert code == STOPPED
    replies, code = serve(
        home_app(runtime), [Call("POST", STOP_PATH, b"{}", JSON_HEADERS)]
    )
    assert replies[0].status == 200
    assert code == STOPPED


def test_a_page_whose_tab_was_closed_raises_page_closed(
    locations: Locations, monkeypatch: pytest.MonkeyPatch
) -> None:
    """0262: any page served by run_server: its tab left, none came back."""
    monkeypatch.setattr(presence, "LEAVING_GRACE_SECONDS", 0.05)
    write_burst(locations.data_dir)
    session = review_session(locations)
    leaving = Call("POST", presence.PRESENCE_PATH, b'{"leaving": true}', JSON_HEADERS)

    async def scenario() -> Reply:
        with ThreadPoolExecutor(1) as executor:
            ports: asyncio.Queue[int] = asyncio.Queue()
            app = ReviewApp(session, PAGE, executor)
            server = asyncio.create_task(run_server(app, 0, ports.put_nowait))
            reply = await send_call(await ports.get(), leaving)
            with pytest.raises(PageClosed):
                await asyncio.wait_for(server, 2)
            return reply

    assert asyncio.run(scenario()).status == 200


def test_a_closed_page_exits_with_its_own_code(locations: Locations) -> None:
    """0262: `user_errors` says it in one line and exits with PAGE_CLOSED."""
    runtime = make_runtime(locations)
    with pytest.raises(typer.Exit) as ended, user_errors(runtime.output):
        raise PageClosed
    assert ended.value.exit_code == ExitCode.PAGE_CLOSED

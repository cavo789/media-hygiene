"""Chromium on the page freeing a phone, two rounds in one tab (0729).

Run in the Playwright image by `tests/e2e/test_phone_round_browser.py`:
`python phone_round_walk.py <page.html> <served|console>`. `served`: the home server
stays, the step of `mh` asks for the page again. `console`: the page's server is gone
for longer than what is called a stop, then another run answers on the same address.
Either way the tab shows the page again by itself, with what is left on the phone.
Exits 1 with the reason on a failure. The image runs Python 3.10.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import TYPE_CHECKING, Any, Final

if TYPE_CHECKING:
    from playwright.sync_api import Page, Route

HOST: Final = "http://mh.test"
RUN: Final = "X-Media-Hygiene-Run"
GONE_MS: Final = 7000  # longer than GRACE_MS (run_follow.js.j2): never said stopped
WAIT_MS: Final = 20000
ROUND: Final = {"deleted": 1, "freed": 2048, "stay": 1, "elsewhere": 0}


def _tile(rank: int, name: str) -> dict[str, Any]:
    """One file of the phone, ticked."""
    return {
        "rank": rank, "case": "library", "name": name, "folder": "Camera",
        "size": 2048, "size_text": "2 KB", "taken": "2025-05-12T17:53:43Z",
        "held": "", "warning": "", "preview": "", "original": "", "ticked": True,
    }  # fmt: skip


def _state(names: list[str], said: dict[str, int] | None) -> dict[str, Any]:
    """`GET api/state` of a round."""
    group = {"folder": "Camera", "files": list(range(len(names))), "aside": 0}
    return {
        "phone": "Galaxy", "decisions_place": "x", "reasons": [], "groups": [group],
        "tiles": [_tile(rank, name) for rank, name in enumerate(names)],
        "round": said,
    }  # fmt: skip


class _Server:
    """The mocked server: the round it is at, whether it answers, its step."""

    def __init__(self, page: str, *, served: bool) -> None:
        """At the first round, up."""
        self.page, self.served = page, served
        self.round, self.up, self.freed, self.over = 1, True, False, False
        self.crashes: list[str] = []

    def crashed(self, error: object) -> None:
        """Keep an error the page's script did not catch."""
        self.crashes.append(str(error))

    def step(self) -> dict[str, Any]:
        """`GET /api/step`: the page asked for, but while the files leave."""
        if self.over:
            return {"state": "done", "id": "a", "code": 0}
        said: dict[str, Any] = {"state": "running", "id": "a", "code": None}
        if not self.freed:
            said |= {"page": "/phone/", "page_asked": str(self.round)}
        return said

    def answer(self, route: Route) -> None:
        """Answer any request of the page, or refuse the connection."""
        if not self.up:
            route.abort("connectionrefused")
            return
        path = "/" + route.request.url.removeprefix(HOST + "/").split("?")[0]
        inner = path.removeprefix("/phone")
        names = ["a.jpg", "b.jpg"] if self.round == 1 else ["b.jpg"]
        bodies: dict[str, Any] = {
            "/api/state": _state(names, ROUND if self.round > 1 else None),
            "/api/file": {"size": 1, "modified": "2026-12-30T10:00:00Z",
                          "ticked": list(range(len(names)))},
            "/api/alive": {"leaving": False},
            "/api/free": {},
        }  # fmt: skip
        if path == "/api/step" and self.served:
            route.fulfill(json=self.step(), headers={RUN: "one"})
        elif inner == "/":
            run = {RUN: f"run{1 if self.served else self.round}"}
            route.fulfill(body=self.page, content_type="text/html", headers=run)
        elif inner in bodies:
            if inner == "/api/free":
                self.freed = True
            run = {RUN: f"run{1 if self.served else self.round}"}
            route.fulfill(json=bodies[inner], headers=run)
        else:
            route.fulfill(status=404)


def _delete(page: Page, server: _Server) -> list[str]:
    """Press the red button, say yes; the tab waits, never says it stopped."""
    page.wait_for_selector("#free:not([disabled])", timeout=WAIT_MS)
    page.click("#free")
    page.click("#mhAskYes", timeout=WAIT_MS)
    page.wait_for_selector("#closed", state="visible", timeout=WAIT_MS)
    if not server.served:
        server.up = False
    page.wait_for_timeout(GONE_MS)
    problems = []
    if page.is_visible("#mhStopped"):
        problems.append("the files leaving the phone are called a stop")
    said = page.inner_text("#closedText")
    if "PowerShell" not in said or "what is left" not in said:
        problems.append(f"the tab waits saying {said!r}")
    return problems


def _second(page: Page, server: _Server) -> list[str]:
    """The page again by itself: what is left, what the last round did, Done."""
    server.round, server.freed, server.up = 2, False, True
    page.wait_for_selector("#round:not([hidden])", timeout=WAIT_MS)
    problems = []
    names = page.locator("#grid .name").all_inner_texts()
    if names != ["b.jpg"]:
        problems.append(f"the second round shows {names}")
    said = page.inner_text("#round")
    if "1 file deleted" not in said or "1 ticked file is still" not in said:
        problems.append(f"the last round is told {said!r}")
    if "Done" not in page.inner_text("#leave"):
        problems.append(f"the button says {page.inner_text('#leave')!r}")
    return problems


def _over(page: Page, server: _Server) -> list[str]:
    """The step over without another page: said, the way home shown."""
    server.over = True
    page.wait_for_function(
        "() => document.getElementById('closedText').textContent.includes('over')",
        timeout=WAIT_MS,
    )
    return [] if page.is_visible("#closedHome") else ["no way home once over"]


def main() -> int:
    """Open the page on a routed origin with the mocked server.

    Returns:
        0 when every check passes, 1 otherwise.
    """
    # pylint: disable-next=import-error,import-outside-toplevel
    from playwright.sync_api import sync_playwright  # noqa: PLC0415

    server = _Server(
        Path(sys.argv[1]).read_text("utf-8"), served=sys.argv[2] == "served"
    )
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch()
        page = browser.new_page()
        page.on("pageerror", server.crashed)
        page.route(HOST + "/**", server.answer)
        page.goto(HOST + ("/phone/" if server.served else "/"))
        problems = _delete(page, server) + _second(page, server)
        if server.served:
            problems += _delete(page, server) + _over(page, server)
        browser.close()
    problems += server.crashes
    print(json.dumps(problems))  # noqa: T201  # the log the test shows
    return int(bool(problems))


if __name__ == "__main__":
    raise SystemExit(main())

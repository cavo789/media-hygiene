"""Chromium on a tab whose server goes and comes back (0791), a disk unplugged (0789).

Run in the Playwright image by `tests/e2e/test_ask_dialog_browser.py`:
`python restart_walk.py <page.html> [<state.json>]` (the home page has a state). The
server is mocked: gone for 2 s then another run answers, the tab reloads without
calling it stopped; gone longer, the tab says so, then hides it once the same run
answers. On the home page, a stick is removed by its button (0788). On a page of photos,
a file whose disk is unplugged says why in the large view.
Exits 1 with the reason on a failure. The image runs Python 3.10.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import TYPE_CHECKING, Any, Final

if TYPE_CHECKING:
    from playwright.sync_api import Page, Route

SITE: Final = "http://mh.test/"
RUN: Final = "X-Media-Hygiene-Run"
STOPPED: Final = "#mhStopped, #stoppedDlg[open]"
SHORT_MS: Final = 2000
WAIT_MS: Final = 15000
WHY: Final = "E:\\Photos is not plugged in."
FILES: Final = (
    "files = [0, 1].map((i) => ({key: 'k' + i, name: 'p' + i, path: 'E:\\\\Photos\\\\p'"
    " + i, thumb: '/thumb/' + i, preview: '/preview/' + i, original: '/o/' + i +"
    " '.mp4', chosen: false, video: i ? '/video/1.mp4' : ''})); cards = files.map(() =>"
    " document.createElement('article'));"
)


class _Server:
    """The mocked server: its run id, whether it is there, the pages it drew."""

    def __init__(self, page: str, state: str) -> None:
        """Up, its first run.

        Args:
            page: The page.
            state: The state of the home page, empty for another page.
        """
        self.page, self.state = page, state
        self.run, self.up = "one", True
        self.drawn = 0
        self.stick = {"busy": False, "drives": ["E"], "drive": "", "state": ""}
        self.asked = ""

    def answer(self, route: Route) -> None:
        """Answer any request of the page, or refuse the connection.

        Args:
            route: The request.
        """
        if not self.up:
            route.abort("connectionrefused")
            return
        path = "/" + route.request.url.removeprefix(SITE).split("?")[0]
        bodies: dict[str, Any] = {
            "/api/state": self.state or "{}",
            "/api/away": json.dumps({"why": WHY}),
            "/api/eject": json.dumps(self.stick),
            "/api/step": '{"id": "one", "state": "pending", "quiet": true}',
            "/api/audit": '{"phase": "idle", "lines": [], "actions": [], "steps": []}',
        }
        kind = "application/json"
        if path == "/":
            self.drawn += 1
            bodies["/"], kind = self.page, "text/html"
        if path == "/api/step" and route.request.method == "POST":
            self.asked = route.request.post_data or ""
        route.fulfill(
            status=200 if path in bodies else 404,
            body=bodies.get(path, "{}"),
            content_type=kind,
            headers={RUN: self.run},
        )


def _beat(page: Page) -> None:
    """Make the tab miss its server now, instead of at its next beat."""
    page.evaluate("window.dispatchEvent(new PageTransitionEvent('pageshow'))")


def _restarted(page: Page, server: _Server) -> list[str]:
    """Gone 2 s, then another run: reloaded, never called stopped."""
    server.up = False
    _beat(page)
    page.wait_for_timeout(SHORT_MS)
    problems = []
    if page.is_visible(STOPPED):
        problems.append("a restart of 2 s is called a stop")
    server.run, server.up = "two", True
    with page.expect_navigation(timeout=WAIT_MS):
        pass
    if server.drawn != 2:
        problems.append(f"the page was drawn {server.drawn} times, not twice")
    return problems


def _gone(page: Page, server: _Server) -> list[str]:
    """Gone for good: said; the same run answering again: no longer said."""
    page.wait_for_timeout(500)  # the reloaded page's first beat
    server.up = False
    _beat(page)
    page.wait_for_selector(STOPPED, state="visible", timeout=WAIT_MS)
    server.up = True
    page.wait_for_function(
        "() => !document.querySelector('#stoppedDlg[open]') &&"
        " (document.querySelector('#mhStopped') || {hidden: true}).hidden",
        timeout=WAIT_MS,
    )
    return [] if server.drawn == 2 else ["the same run made the tab reload"]


def _ejected(page: Page, server: _Server) -> list[str]:
    """One button per stick, its step asked; released, then gone: each one said."""
    page.click("#ejectCard [data-eject]", timeout=WAIT_MS)
    page.wait_for_timeout(500)
    asked = json.loads(server.asked or "{}")
    problems = []
    if (asked.get("name"), asked.get("fields")) != ("eject", {"drive": "E:"}):
        problems.append(f"the button asks {server.asked!r}")
    server.stick = {"busy": False, "drives": [], "drive": "E", "state": "released"}
    page.reload()
    for words, after in (("E: is released.", "gone"), ("you can remove it.", "")):
        page.wait_for_function(
            "(words) => document.getElementById('ejectCard').textContent"
            ".includes(words)",
            arg=words,
            timeout=WAIT_MS,
        )
        if after == "gone" and page.query_selector("#ejectCard [data-eject]"):
            problems.append("a stick released keeps its button")
        server.stick = {**server.stick, "state": after or "gone"}
    return problems


def _unplugged(page: Page) -> list[str]:
    """A photo, then a video of a disk not plugged in: why, under its preview."""
    problems = []
    page.evaluate(FILES)
    for index, name in enumerate(("photo", "video")):
        page.evaluate(f"largeAt({index})")
        page.wait_for_function(
            "(why) => document.getElementById('movieSaid').textContent === why",
            arg=WHY,
            timeout=WAIT_MS,
        )
        page.wait_for_timeout(300)  # the video's own error comes after
        if page.inner_text("#movieSaid") != WHY or page.is_visible("#movie"):
            problems.append(f"the {name}: {page.inner_text('#movieSaid')!r}")
    return problems


def main() -> int:
    """Open the page on a routed origin with the mocked server.

    Returns:
        0 when every check passes, 1 otherwise.
    """
    # pylint: disable-next=import-error,import-outside-toplevel
    from playwright.sync_api import sync_playwright  # noqa: PLC0415

    texts = [Path(path).read_text("utf-8") for path in sys.argv[1:3]]
    home = len(texts) > 1
    server = _Server(texts[0], texts[1] if home else "")
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch()
        page = browser.new_page()
        page.route(SITE + "**", server.answer)
        page.goto(SITE)
        page.wait_for_timeout(500)  # its first beat: the run it was drawn by
        problems = _restarted(page, server) + _gone(page, server)
        problems += _ejected(page, server) if home else _unplugged(page)
        browser.close()
    print("\n".join(problems))  # noqa: T201  # the log the test shows
    return int(bool(problems))


if __name__ == "__main__":
    raise SystemExit(main())

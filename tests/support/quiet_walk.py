"""Chromium runs a step without the window of mh (0506, 0586): one question, its Stop.

Run in the Playwright image by `tests/e2e/test_ask_dialog_browser.py`:
`python quiet_walk.py <home.html> <state.json>`; the home server's answers are mocked:
*clean* chosen on the home page, its question, its output, its Stop, its end. Exits 1
with the reason on a failure. The image runs Python 3.10.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import TYPE_CHECKING, Any, Final

if TYPE_CHECKING:
    from playwright.sync_api import Page, Route

SITE: Final = "http://mh.test/"
STEP: Final = {"id": "q1", "quiet": True, "stops": True, "undo": True}
COMMAND: Final = "mh clean"
# What the page's one dispatcher reads: a button naming its action.
RUN_JS: Final = """(name) => {
  document.body.insertAdjacentHTML('beforeend',
    `<button type="button" id="walkRun" data-run="${name}"></button>`);
  const added = document.getElementById('walkRun');
  added.click();
  added.remove();
}"""


class _Server:
    """The mocked home server: nothing runs, then the step, until it is stopped."""

    def __init__(self, state: str) -> None:
        """Start idle.

        Args:
            state: The home page's state, as JSON.
        """
        self.state = state
        self.now: dict[str, Any] = {"state": "idle", "id": None, "code": None}
        self.sent: list[dict[str, Any]] = []
        self.stopped: list[str] = []

    def answer(self, route: Route) -> None:
        """Answer any request of the page.

        Args:
            route: The request.
        """
        path = "/" + route.request.url.removeprefix(SITE).split("?")[0]
        said: dict[str, Any] = {}
        if path == "/api/state":
            route.fulfill(body=self.state, content_type="application/json")
            return
        if path == "/api/step" and route.request.method == "POST":
            self.sent.append(route.request.post_data_json)
            said = {**STEP, "command": COMMAND, "kept": True}
            self.now = {**said, "state": "running", "code": None}
        elif path == "/api/step":
            said = self.now
        elif path == "/api/step/output":
            said = {"output": "line one\n<b>line two</b>\n"}
        elif path == "/api/step/stop":
            self.stopped.append(route.request.post_data_json["id"])
            self.now = {**self.now, "state": "done", "code": 130}
        elif path == "/api/audit":
            said = {"phase": "idle", "steps": [], "lines": [], "actions": []}
        else:  # nothing else is served: the page goes without it
            route.fulfill(status=404, body="{}", content_type="application/json")
            return
        route.fulfill(body=json.dumps(said), content_type="application/json")


def _ask(page: Page, server: _Server) -> list[str]:
    """Choose *clean*: Cancel sends nothing; the verb sends the answer, once."""
    problems: list[str] = []
    page.evaluate(RUN_JS, "clean")
    if page.is_visible("#confirmDlg"):  # a fast path: its twin offered first (0593)
        page.click("#twinGo")
    page.wait_for_selector("#mhAsk[open]")
    title = page.inner_text("#mhAskTitle")
    page.click("#mhAskNo")
    if server.sent:
        problems.append("Cancel ran the step")
    page.evaluate(RUN_JS, "clean")
    page.wait_for_selector("#mhAsk[open]")
    page.click("#mhAskYes")
    page.wait_for_selector("#mhStepDlg[open]")
    answers = [sent.get("answer") for sent in server.sent]
    if answers != [{"choice": "yes", "asked": title}]:
        problems.append(f"sent {answers}")
    return problems


def _follow(page: Page, server: _Server) -> list[str]:
    """Its output as text, a question told, closed and opened again, then its Stop."""
    problems: list[str] = []
    page.wait_for_selector("#mhStepOut:not([hidden])")
    if "<b>line two</b>" not in page.inner_text("#mhStepOut"):
        problems.append("the output is not shown as text")
    server.now["asks"] = True
    page.wait_for_selector("#mhStepAsk:not([hidden])", timeout=5000)
    page.click("#mhStepDlg button[type=submit]")
    page.wait_for_selector("#mhStepDlg", state="hidden")
    page.click("#mhStepChip")
    page.wait_for_selector("#mhStepDlg[open]")
    page.click("#mhStepStop")
    page.wait_for_selector("#mhStepBack:not([hidden])", timeout=5000)
    if server.stopped != ["q1"]:
        problems.append(f"stopped {server.stopped}")
    if page.is_visible("#mhStepStop") or not page.is_visible("#mhStepOut"):
        problems.append("the end keeps Stop, or drops the output")
    if "130" not in page.inner_text("#mhStepSay"):
        problems.append(f"the end says {page.inner_text('#mhStepSay')!r}")
    page.click("#mhStepDlg button[type=submit]")
    page.wait_for_selector("#mhStepDlg", state="hidden")
    return problems


def main() -> int:
    """Open the home page on a routed origin with the mocked server.

    Returns:
        0 when every check passes, 1 otherwise.
    """
    # pylint: disable-next=import-error,import-outside-toplevel
    from playwright.sync_api import sync_playwright  # noqa: PLC0415

    body = Path(sys.argv[1]).read_text("utf-8")
    server = _Server(Path(sys.argv[2]).read_text("utf-8"))
    problems: list[str] = []
    with sync_playwright() as playwright:
        page = playwright.chromium.launch().new_page()
        page.on("pageerror", lambda error: problems.append(str(error)))
        page.route(SITE + "**", server.answer)
        page.route(
            SITE, lambda route: route.fulfill(body=body, content_type="text/html")
        )
        page.goto(SITE)
        page.wait_for_selector("#loading", state="hidden")
        problems += _ask(page, server) + _follow(page, server)
    print("\n".join(problems))  # noqa: T201  # the log the test shows
    return int(bool(problems))


if __name__ == "__main__":
    raise SystemExit(main())

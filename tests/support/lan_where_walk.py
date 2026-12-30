"""Chromium on the PC's card of a network that is not home (0685): asked, then answered.

Run in the Playwright image by `tests/e2e/test_ask_dialog_browser.py`:
`python lan_where_walk.py <home.html> <state.json>`; the home server's answers are
mocked: the card asks, the answer is sent once, the next server's card (opened for the
session, then through a VPN) is drawn. Exits 1 with the reason on a failure. The image
runs Python 3.10.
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
WHERE: Final = {
    "away": "",
    "vpn": False,
    "awayHelp": "/docs/x",
    "open": "/api/lan/open",
}
IDLE: Final = {"phase": "idle", "lines": [], "actions": [], "steps": []}
OPEN: Final = {
    "url": "https://10.0.0.9:8088/",
    "code": "0123 4567",
    "qr": "<svg></svg>",
    "authority": {"id": "a", "limited": True, "ends": "2027-01-20", "ending": True},
}


class _Server:
    """The mocked home server, and the one `mh` starts after the answer."""

    def __init__(self, page: str, state: str) -> None:
        """Start on another network than home.

        Args:
            page: The home page.
            state: Its state, as JSON.
        """
        self.page, self.state = page, state
        self.card: dict[str, Any] = {**WHERE, "problem": "other"}
        self.run = "one"
        self.sent: list[dict[str, Any]] = []

    def answer(self, route: Route) -> None:
        """Answer any request of the page.

        Args:
            route: The request.
        """
        path = "/" + route.request.url.removeprefix(SITE).split("?")[0]
        run = self.run
        if path == "/api/lan/open":
            self.sent.append(route.request.post_data_json)
            self.card = {**WHERE, **OPEN, "away": "paired"}
            self.run = "two"  # another server answers from now on
        kind = "text/html" if path == "/" else "application/json"
        body = self._bodies().get(path)
        status = 404 if body is None else 200  # the page goes without the rest
        # `respond.py` sends the run of the server that took the request.
        route.fulfill(
            status=status, body=body or "{}", content_type=kind, headers={RUN: run}
        )

    def _bodies(self) -> dict[str, str]:
        """What is served now.

        Returns:
            The bodies, by path.
        """
        return {
            "/": self.page,
            "/api/state": self.state,
            "/api/lan": json.dumps(self.card),
            "/api/lan/open": json.dumps({"opening": True}),
            "/api/audit": json.dumps(IDLE),
        }


def _asked(page: Page, server: _Server) -> list[str]:
    """The question, no code nor QR code; the answer sent once, the page back."""
    problems: list[str] = []
    page.wait_for_selector("#lanOther:not([hidden])")
    if page.is_visible("#lanPair") or page.is_visible("#lanNone"):
        problems.append("another network: the card shows more than the question")
    page.check("#lanAccept")
    page.click("#lanOnce")
    page.wait_for_selector("#lanWhere:not([hidden])", timeout=15000)
    if server.sent != [{"as": "paired"}]:
        problems.append(f"sent {server.sent}")
    if page.is_visible("#lanOther") or not page.is_visible("#lanCode"):
        problems.append("opened: the question stays, or the code is missing")
    if "2027-01-20" not in page.inner_text("#lanAuthorityNote"):
        problems.append("the end of the phones' certificate is not said")
    return problems


def _through_a_vpn(page: Page, server: _Server) -> list[str]:
    """The card under `mh --lan --vpn`, then without a VPN connected."""
    problems: list[str] = []
    server.card = {**WHERE, **OPEN, "vpn": True}
    page.reload()
    page.wait_for_selector("#lanWhere:not([hidden])")
    if "VPN" not in page.inner_text("#lanOpen"):
        problems.append("the VPN's address is said to be the Wi-Fi's")
    server.card = {**WHERE, "problem": "vpn"}
    page.reload()
    page.wait_for_selector("#lanNoVpn:not([hidden])")
    if page.is_visible("#lanOther") or page.is_visible("#lanPair"):
        problems.append("no VPN: the card shows more than that")
    return problems


def main() -> int:
    """Open the home page on a routed origin with the mocked server.

    Returns:
        0 when every check passes, 1 otherwise.
    """
    # pylint: disable-next=import-error,import-outside-toplevel
    from playwright.sync_api import sync_playwright  # noqa: PLC0415

    server = _Server(*(Path(path).read_text("utf-8") for path in sys.argv[1:3]))
    errors: list[str] = []
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch()
        page = browser.new_page()
        page.on("pageerror", lambda error: errors.append(str(error)))
        page.route(SITE + "**", server.answer)
        page.goto(SITE)
        page.wait_for_selector("#loading", state="hidden")
        problems = [*_asked(page, server), *_through_a_vpn(page, server)]
        browser.close()
    problems += errors
    print("\n".join(problems))  # noqa: T201  # the log the test shows
    return int(bool(problems))


if __name__ == "__main__":
    raise SystemExit(main())

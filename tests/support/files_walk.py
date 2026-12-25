"""Every page in Chromium under its own policy, its scripts and styles as files (0672).

Run in the Playwright image by `tests/e2e/test_page_files_browser.py`:
`python files_walk.py /shots/site.json`: each page's body and headers, each file. Fails
on anything the policy refuses, on a name a script does not find (the order of the
files, their shared scope), on a style not applied; then a file gone once: the page asks
itself again. The image runs Python 3.10: nothing newer here.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import TYPE_CHECKING, Any, Final

if TYPE_CHECKING:
    from playwright.sync_api import Page, Route

SITE: Final = "http://127.0.0.1:8765"
# Leaflet's empty picture for a map tile it takes away: refused by `img-src`.
_KNOWN: Final = "Loading the image 'data:image/gif"
# What a page without its server says is its own business; these say its code is broken.
_BROKEN: Final = ("SyntaxError", "is not defined", "before initialization", "mhData")
_SETTLE_MS: Final = 300
THEMED: Final = (
    "getComputedStyle(document.documentElement).getPropertyValue('--mk-ink') !== ''"
)


class Site:
    """The pages and files as the server sends them."""

    def __init__(self, site: dict[str, Any]) -> None:
        """Keep them; nothing asked yet."""
        self.site = site
        self.gone: str = ""  # a file answered 404 once
        self.asked: list[str] = []

    def answer(self, route: Route) -> None:
        """Answer a request: a page, a file, else 503 as a server that is busy."""
        path = route.request.url[len(SITE) :].split("?")[0]
        self.asked.append(path)
        if self.gone and path == self.gone:
            self.gone = ""
            route.fulfill(status=404, body="")
            return
        found = self.site.get(path)
        if found is None:
            route.fulfill(status=503, body="{}", content_type="application/json")
            return
        route.fulfill(status=200, body=found["body"], headers=found["headers"])


def _visit(page: Page, path: str, said: list[str]) -> list[str]:
    """Open a page; what its policy refused, what its scripts did not find."""
    said.clear()
    page.goto(SITE + path, wait_until="load")
    page.wait_for_timeout(_SETTLE_MS)
    return [
        f"{path}: {line}"
        for line in said
        if ("Content Security Policy" in line and _KNOWN not in line)
        or any(broken in line for broken in _BROKEN)
    ]


def _recovers(page: Page, site: Site, path: str) -> list[str]:
    """A file gone once: the page is asked again, once, and gets it."""
    page.goto(SITE + path, wait_until="load")
    site.gone = next(name for name in site.asked[::-1] if name.endswith(".js"))
    page.context.clear_cookies()
    page.evaluate("sessionStorage.clear()")
    site.asked.clear()
    with page.expect_navigation(wait_until="load"):
        page.evaluate("void location.reload()")
    page.wait_for_timeout(_SETTLE_MS * 3)
    times = site.asked.count(path)
    return [] if times == 2 else [f"a file gone: the page asked {times} times, not 2"]


def main() -> str:
    """Walk the pages, then the recovery.

    Returns:
        What is refused or missing, a line each; empty when all is right.
    """
    # pylint: disable-next=import-error,import-outside-toplevel
    from playwright.sync_api import sync_playwright  # noqa: PLC0415

    site = Site(json.loads(Path(sys.argv[1]).read_text("utf-8")))
    pages = [path for path in site.site if not path.endswith((".js", ".css"))]
    errors: list[str] = []
    said: list[str] = []
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch()
        page = browser.new_page()
        page.on("console", lambda message: said.append(message.text))
        page.on("pageerror", lambda error: said.append(f"{error.name}: {error}"))
        page.route("**/*", site.answer)
        for path in pages:
            errors += _visit(page, path, said)
            if path != "/screen" and not page.evaluate(THEMED):
                errors.append(f"{path}: the theme is not applied")
        # A context of its own: the browser's cache would hide the file gone.
        fresh = browser.new_context().new_page()
        fresh.route("**/*", site.answer)
        errors += _recovers(fresh, site, pages[0])
        browser.close()
    return "\n".join(errors)


if __name__ == "__main__":
    sys.exit(main() or 0)  # a text: written on stderr, exit code 1

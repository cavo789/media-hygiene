"""Chromium asks a tile's failed picture again once, then shows an icon that says why.

Run in the Playwright image by `tests/e2e/test_ask_dialog_browser.py` (0313):
`python retry_walk.py <page.html>`. A picture failing once is shown after its second
request; one always failing is asked twice, never more, and leaves the icon and its
tooltip. Exits 1 with the reason on a failure. Python 3.10 in the image.
"""

from __future__ import annotations

import sys
from collections import Counter
from pathlib import Path
from typing import TYPE_CHECKING, Final

if TYPE_CHECKING:
    from collections.abc import Callable

    from playwright.sync_api import Page, Route

ORIGIN: Final = "http://mh.test/"
WAIT_MS: Final = 8000
SETTLED_MS: Final = 2500  # longer than the page's delay before its second try
SETUP: Final = (
    "const box = document.createElement('div'); box.id = 'tried';"
    "box.append(cardPicture('/preview/once.jpg', 'once'),"
    " cardPicture('/preview/never.jpg', 'never'));"
    "document.body.prepend(box);"
)
PIXEL: Final = bytes.fromhex(
    "89504e470d0a1a0a0000000d49484452000000010000000108060000001f15c489"
    "0000000d49444154789c6360000002000001e221bc330000000049454e44ae426082"
)


def _serve(html: str, asked: Counter[str]) -> Callable[[Route], None]:
    """The page; `once.jpg` fails the first time, `never.jpg` every time."""

    def serve(route: Route) -> None:
        path = route.request.url.removeprefix(ORIGIN)
        if not path.startswith("preview/"):
            route.fulfill(body=html, content_type="text/html")
            return
        asked[path] += 1
        if path == "preview/once.jpg" and asked[path] > 1:
            route.fulfill(body=PIXEL, content_type="image/png")
        else:
            route.fulfill(status=404, body="")

    return serve


def _walked(page: Page, asked: Counter[str]) -> list[str]:
    """Both tiles after their second try, then nothing more asked."""
    page.evaluate(f"() => {{ {SETUP} }}")
    page.wait_for_selector("#tried .empty", timeout=WAIT_MS)
    page.wait_for_function(
        "document.querySelector('#tried img')?.naturalWidth === 1", timeout=WAIT_MS
    )
    page.wait_for_timeout(SETTLED_MS)
    errors: list[str] = []
    if dict(asked) != {"preview/once.jpg": 2, "preview/never.jpg": 2}:
        errors.append(f"requests: {dict(asked)}, two of each expected")
    text, title = page.evaluate(
        "() => { const n = document.querySelector('#tried .empty');"
        " return [n.textContent, n.title]; }"
    )
    if text != "📷" or not title:
        errors.append(f"the failed tile shows {text!r}, its tooltip {title!r}")
    return errors


def main() -> list[str]:
    """Serve the page and let two tiles fail.

    Returns:
        What went wrong; empty when every check passes.
    """
    # pylint: disable-next=import-error,import-outside-toplevel
    from playwright.sync_api import sync_playwright  # noqa: PLC0415

    html = Path(sys.argv[1]).read_text("utf-8")
    asked: Counter[str] = Counter()
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch()
        page = browser.new_page()
        page.route(ORIGIN + "**", _serve(html, asked))
        page.goto(ORIGIN)
        errors = _walked(page, asked)
        browser.close()
    return errors


if __name__ == "__main__":
    sys.exit("\n".join(main()) or None)  # a text: printed, exit code 1

"""Every page in Chromium with its files, under the policy it is sent with (0672).

Heavy (the Playwright image): CI only, where `MEDIA_HYGIENE_E2E_BROWSER` is set.
"""

from __future__ import annotations

import json
from http import HTTPStatus
from pathlib import Path
from typing import TYPE_CHECKING, Final

from media_hygiene import places as places_static
from media_hygiene.i18n.templates import translated_environment
from media_hygiene.places.app import PAGE_POLICY
from media_hygiene.review.http import ContentType, Response
from media_hygiene.review.nonce import sealed
from media_hygiene.review.page_files import page_file_response
from media_hygiene.review.page_header import PAGE_STEPS
from media_hygiene.review.videos import NEAR_POLICY
from media_hygiene.services.home import home_page
from tests.support.asset_pages import FILE_PATH
from tests.support.page_render import served_page
from tests.support.pages_browser import (
    BROWSER_ONLY,
    BrowserRun,
    build_browser,
    run_browser,
)

if TYPE_CHECKING:
    from collections.abc import Iterator

pytestmark = list(BROWSER_ONLY)
_SUPPORT: Final = Path(__file__).parents[1] / "support"
_PLACES: Final = "places.html.j2"
_LEAFLET: Final = {
    "leaflet.js": ContentType.JAVASCRIPT,
    "leaflet.css": ContentType.CSS,
}


def _pages() -> Iterator[tuple[str, str, str]]:
    """Each page: its path, its text, its policy."""
    yield "/home", home_page().decode(), NEAR_POLICY
    yield "/phone", home_page(remote=True).decode(), NEAR_POLICY
    for template in sorted(PAGE_STEPS):
        policy = PAGE_POLICY.format(tiles="") if template == _PLACES else NEAR_POLICY
        yield f"/{template}", served_page(template), policy
    screen = translated_environment("media_hygiene.slideshow", escaped=("html", "j2"))
    values = dict.fromkeys(("title_seconds", "banner_seconds"), 1)
    names = ("wait_prefix", "code_shown", "ended_prefix", "photos_only", "show_path")
    text = screen.get_template("screen.html.j2").render(
        **dict.fromkeys(names, "/x"), **values, avoid_path="/x"
    )
    yield "/screen", text, NEAR_POLICY


def _site() -> dict[str, dict[str, object]]:
    """What the server would send, by path."""
    site: dict[str, dict[str, object]] = {}
    files: set[str] = set()
    for path, text, policy in _pages():
        answer = Response(HTTPStatus.OK, text.encode(), ContentType.HTML, policy=policy)
        body, sent = sealed(answer)
        headers = {"Content-Type": ContentType.HTML, "Content-Security-Policy": sent}
        site[path] = {"body": body.decode(), "headers": headers}
        files.update(FILE_PATH.findall(text))
    for path in files:
        found = page_file_response(path)
        assert found is not None
        headers = {"Content-Type": found.content_type}
        site[path] = {"body": found.body.decode(), "headers": headers}
    for name, kind in _LEAFLET.items():
        source = Path(places_static.__file__).parent / "static" / name
        site[f"/{name}"] = {
            "body": source.read_text("utf-8"),
            "headers": {"Content-Type": kind},
        }
    return site


def test_no_page_is_refused_a_script_or_a_style_nor_misses_a_name(
    tmp_path: Path,
) -> None:
    """Every template, the home page, the phone's, the TV's; then a file gone once."""
    shots = tmp_path / "shots"
    shots.mkdir()
    (shots / "site.json").write_text(json.dumps(_site()), "utf-8")
    build_browser()
    run = BrowserRun(
        name="media-hygiene-files-walk",
        scripts=(_SUPPORT / "files_walk.py",),
        args=("/shots/site.json",),
        network="bridge",  # the script installs playwright first
    )
    assert run_browser(run, shots) == ""

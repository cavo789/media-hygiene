"""The page freeing a phone comes back in its tab, round after round (0729).

Heavy (the Playwright image): CI only, where `MEDIA_HYGIENE_E2E_BROWSER` is set.
"""

from __future__ import annotations

from pathlib import Path
from typing import Final

import pytest

from media_hygiene.review.phone_file import PHONE_DECISIONS
from media_hygiene.review.place import DecisionsPlace
from media_hygiene.services.phone_review import PhoneServed, phone_page
from tests.support.asset_pages import page_text
from tests.support.pages_browser import (
    BROWSER_ONLY,
    BrowserRun,
    build_browser,
    run_browser,
)

pytestmark = list(BROWSER_ONLY)
_WALK: Final = Path(__file__).parents[1] / "support" / "phone_round_walk.py"


@pytest.mark.parametrize("served", [True, False], ids=["home", "console"])
def test_the_page_comes_back_with_what_is_left(tmp_path: Path, *, served: bool) -> None:
    """Delete, the wait never called a stop, then what is left and what was done."""
    place = DecisionsPlace(PHONE_DECISIONS, PHONE_DECISIONS)
    drawn = phone_page(place, PhoneServed() if served else None)
    page = tmp_path / "phone.html"
    page.write_text(page_text(drawn()), "utf-8")
    shots = tmp_path / "shots"
    shots.mkdir()
    build_browser()
    run = BrowserRun(
        name="media-hygiene-phone-round-walk",
        scripts=(_WALK, page),
        # `/tmp` of the browser's container
        args=("/tmp/phone.html", "served" if served else "console"),  # noqa: S108
        network="bridge",  # the script installs playwright first
    )
    assert run_browser(run, shots) == ""

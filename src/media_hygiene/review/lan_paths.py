"""What a paired phone may ask of the home server under `mh --lan` (0269, 0360).

An explicit list, every other path refused (`lan_app`): the home page's reads, the
audit's progress (never its start: an audit follows a change made on the PC, 0427),
the albums (0297), and `library`/`browse` served by the home server (0356) with their
pictures, and the presence (0416: an open phone keeps the server up). Their
searches and folder lists are `POST` but change nothing; what
writes (*set aside*, *Apply now*, a move, a rule, a name refused) stays the PC's
(`write_routes`, 0429: whatever the settings). `[review] lan_phone_originals` adds the
originals (`/original/`), a read (0427).
"""

from __future__ import annotations

from dataclasses import replace
from typing import TYPE_CHECKING, Final

from media_hygiene.docs.pages import DOCS_PREFIX
from media_hygiene.review.album_show import ALBUM_STEP, SLIDESHOW_PAGE, TV_CHOOSE
from media_hygiene.review.away import AWAY_PATH
from media_hygiene.review.home_assets import ASSETS_PREFIX, FAVICON_PATH
from media_hygiene.review.home_audit_api import AUDIT_PATH
from media_hygiene.review.home_more_api import SAFETY_PATH
from media_hygiene.review.home_views import REPORTS_PREFIX
from media_hygiene.review.http import ContentType
from media_hygiene.review.local_app import PAGE_PATH, STATE_PATH
from media_hygiene.review.presence import PRESENCE_PATH
from media_hygiene.review.step_watch import PLACES_PAGE, STEP_PATH
from media_hygiene.review.videos import VIDEO_PREFIX
from media_hygiene.search.app import SEARCH_PAGE_PATH, SEARCH_PATH
from media_hygiene.search.chosen_api import CHOSEN_PATH
from media_hygiene.search.folders import BROWSE_PATH, FOLDER_POSTS, FOLDERS_PATH
from media_hygiene.search.former_page import FORMER_PAGE, FORMER_PREFIX
from media_hygiene.search.views import ORIGINAL_PREFIX, PREVIEW_PREFIX, THUMB_PREFIX
from media_hygiene.share import album_page as albums
from media_hygiene.slideshow.routes import SCREENS_PATH, SHOW_PATH

if TYPE_CHECKING:
    from media_hygiene.review.http import Request, Response

LAN_PATH: Final = "/api/lan"  # the PC's card: the code, its QR code (`lan_app`)
# `GET /api/step`: the chip of every page, read-only (0661); its `POST` stays the PC's.
_HOME_READS: Final = frozenset(
    {PAGE_PATH, STATE_PATH, AUDIT_PATH, FAVICON_PATH, STEP_PATH, SAFETY_PATH}
    | {AWAY_PATH}  # why a photo does not open (0789)
)
_SEARCH_READS: Final = frozenset(
    {SEARCH_PAGE_PATH, FORMER_PAGE, BROWSE_PATH, FOLDERS_PATH}
)
READ_PATHS: Final = _HOME_READS | _SEARCH_READS | {CHOSEN_PATH} | albums.PHONE_READS
_HOME_PREFIXES: Final = (REPORTS_PREFIX, ASSETS_PREFIX, DOCS_PREFIX)
# A photo opens at its preview size: never an original over the Wi-Fi.
_SEARCH_PREFIXES: Final = (THUMB_PREFIX, PREVIEW_PREFIX, VIDEO_PREFIX, FORMER_PREFIX)
# The slideshow in the home server (0417): its remote, its show, its pictures, an album
# started (`album_show`); never its card of the code (`/api/lan`, the PC's).
_SHOW: Final = SLIDESHOW_PAGE.removesuffix("/")
SHOW_CARD: Final = f"{_SHOW}{LAN_PATH}"
READ_PREFIXES: Final = (
    SLIDESHOW_PAGE,
    PLACES_PAGE,  # the map to look at (0613): its `POST`s, which save, stay the PC's
    *_HOME_PREFIXES,
    *_SEARCH_PREFIXES,
    *albums.PHONE_READ_PREFIXES,
)
# `POST /api/alive`: an open phone keeps the PC's server up (0416).
_SAYS: Final = frozenset({SEARCH_PATH, PRESENCE_PATH})
# The `POST`s a phone may send: reads, but an album's change (0295: never a photo's).
# No album change from a phone: albums are made on the PC (0435, decided 2026-10-27).
# The slideshow's remote moves the show held in memory and pairs a TV (0417), a folder
# or a month chosen on the phone starts one (0455): no file.
_SHOW_POSTS: Final = {f"{_SHOW}{SHOW_PATH}", f"{_SHOW}{SCREENS_PATH}", TV_CHOOSE}
POST_PATHS: Final = _SAYS | FOLDER_POSTS | _SHOW_POSTS
# The one acting step a paired phone may start on the PC (0444, maintainer 2026-10-28):
# an album saved on the PC, on the TV (`lan_show`). Every other step stays the PC's.
PHONE_STEPS: Final = frozenset({ALBUM_STEP})
# The steps a phone opens as pages instead of asking the PC to run them.
PHONE_PAGES: Final = {"mh library": SEARCH_PAGE_PATH, "mh places": PLACES_PAGE}
_GET, _POST = "GET", "POST"
# The controls of a page of photos to pick that write, hidden on a phone (0429).
PHONE_HIDDEN: Final = (
    "#setAside", "#takeBack", "#chosen", "#applyBar", "#ruleOpen", "#moveBar",
    "#moveMenu",
    ".unname", ".writes",
    # Nothing to pick on a phone, no keyboard, albums made on the PC (2026-10-27).
    "#albumBar", "#keys", ".tick",
)  # fmt: skip


def phone_may(request: Request, *, originals: bool = False) -> bool:
    """Tell whether a paired phone may ask this.

    Args:
        request: The request.
        originals: `[review] lan_phone_originals`: the originals may be downloaded.

    Returns:
        True for a listed read (`GET`) or a listed `POST`.
    """
    path = request.path
    if request.method == _GET:
        if originals and path.startswith(ORIGINAL_PREFIX):
            return True
        if path == SHOW_CARD:
            return False
        return path in READ_PATHS or path.startswith(READ_PREFIXES)
    return request.method == _POST and path in POST_PATHS


def phone_marked(response: Response) -> Response:
    """Mark a page sent to a phone: its controls that write are hidden (0429).

    Args:
        response: What the home page answered.

    Returns:
        The page with `<html data-phone …>`; anything else as it was.
    """
    if response.content_type is not ContentType.HTML:
        return response
    body = response.body.replace(b"<html ", b"<html data-phone ", 1)
    return replace(response, body=body)

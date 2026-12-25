"""`GET /assets/app/<name>-<hash>.js|css`: the scripts and styles of the pages (0672).

A template writes `{% script "search" %}…{% endscript %}` or `{% style "frame" %}…
{% endstyle %}` (`i18n/page_tags`): the code goes to a file named after its content, the
page keeps its address and the data. The browser keeps the file a year without asking
(`immutable`), across pages and runs: another language, another image or an edited
template gives another name. A file exists once a page naming it was drawn by this
server; an address of an older one is 404, and the page reloads itself once
(`page_files.html.j2`).

The files are the same for everyone and hold nothing of the user (each value a script
needs stays in the page, `no-store`; `tests/unit/test_page_files.py` reads every
template): any device that may see a page, paired or not, gets them.
"""

from __future__ import annotations

import hashlib
from http import HTTPStatus
from typing import Final

from media_hygiene.review.http import ContentType, Response

PAGE_FILES_PREFIX: Final = "/assets/app/"
KEPT_S: Final = 365 * 24 * 60 * 60  # never changes under its name: a year
_HASH_DIGITS: Final = 16
_KINDS: Final = {".js": ContentType.JAVASCRIPT, ".css": ContentType.CSS}
_FILES: Final[dict[str, bytes]] = {}  # what the pages drawn by this run name


def page_file(name: str, suffix: str, content: str) -> str:
    """Keep a script or a style, to serve it to the pages that name it.

    Args:
        name: What it holds, for the browser's tools: `search`.
        suffix: `.js` or `.css`.
        content: Its code.

    Returns:
        Its address.
    """
    body = content.encode()
    digest = hashlib.sha256(body).hexdigest()[:_HASH_DIGITS]
    path = f"{PAGE_FILES_PREFIX}{name}-{digest}{suffix}"
    _FILES.setdefault(path, body)
    return path


def page_file_response(path: str) -> Response | None:
    """Serve a script or a style of the pages.

    Args:
        path: The path asked for.

    Returns:
        The file, kept for good by the browser; 404 for one no page of this run names;
        None for a path that is no page's file.
    """
    if not path.startswith(PAGE_FILES_PREFIX):
        return None
    body = _FILES.get(path)
    if body is None:
        return Response(HTTPStatus.NOT_FOUND)
    kind = _KINDS[f".{path.rpartition('.')[2]}"]
    return Response(HTTPStatus.OK, body, kind, max_age=KEPT_S)

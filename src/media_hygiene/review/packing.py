"""Text answers sent compressed (0672): HTML, JSON, scripts, styles, by three quarters.

Only when the browser accepts gzip, from `SMALLEST` bytes on, for a text (a picture, a
video, a zip are compressed already), never for a part of a file (`Range`). The length
announced is the compressed body's (0676: the next answer starts where this one ends).
A big body is compressed in a thread; a file that never changes under its name
(`page_files`) once per run.

A compressed length says how much a body repeats itself: an attacker who can add text
to an answer and watch its size guesses a secret in it, letter by letter (BREACH). So an
answer holding a pairing code or an album's link is `secret` and sent as it is. The
nonce is drawn anew for each answer, the pairing cookies are never in a body.
"""

from __future__ import annotations

import asyncio
import gzip
from functools import lru_cache
from typing import TYPE_CHECKING, Final

from media_hygiene.review.http import ContentType
from media_hygiene.review.page_files import KEPT_S

if TYPE_CHECKING:
    from media_hygiene.review.http import Request, Response

SMALLEST: Final = 1024  # bytes: below, the head weighs as much as what is saved
_IN_THREAD: Final = 32 * 1024  # bytes: above, never on the event loop
_LEVEL: Final = 5  # of an answer made for one request
_BEST: Final = 9  # of a file compressed once per run
_FILES_KEPT: Final = 128
_TEXTS: Final = frozenset(
    {
        ContentType.HTML,
        ContentType.JSON,
        ContentType.TEXT,
        ContentType.JAVASCRIPT,
        ContentType.CSS,
        ContentType.MANIFEST,
    }
)
VARY: Final = "Vary: Accept-Encoding"
_PACKED: Final = ("Content-Encoding: gzip", VARY)


def accepts_gzip(request: Request) -> bool:
    """Tell whether the browser takes a compressed answer to this request.

    Args:
        request: The request.

    Returns:
        True when `Accept-Encoding` names `gzip` (or `*`) and does not weigh it 0;
        False for a part of a file (`Range`).
    """
    if "range" in request.headers:
        return False
    weights: dict[str, bool] = {}
    for part in request.headers.get("accept-encoding", "").lower().split(","):
        name, _semicolon, weight = part.partition(";")
        weights[name.strip()] = _wanted(weight)
    return weights.get("gzip", weights.get("*", False))


def _wanted(weight: str) -> bool:
    """Tell whether an encoding is accepted, from its weight.

    Args:
        weight: E.g. `q=0.5`; empty without one.

    Returns:
        False for a weight of 0, or one that is not a number.
    """
    if not weight.strip():
        return True
    try:
        return float(weight.strip().removeprefix("q=")) > 0
    except ValueError:
        return False


async def packed(
    response: Response, body: bytes, *, asked: bool
) -> tuple[bytes, tuple[str, ...]]:
    """The body to send, compressed when it may be, and the head lines that say it.

    Args:
        response: The answer.
        body: Its body, as `sealed`.
        asked: The browser takes gzip.

    Returns:
        The body, and its header lines (`Vary` even when sent as it is: another
        browser would get it compressed).
    """
    if (
        response.part is not None
        or response.secret
        or response.content_type not in _TEXTS
        or len(body) < SMALLEST
    ):
        return body, ()
    if not asked:
        return body, (VARY,)
    if response.max_age >= KEPT_S:
        return await asyncio.to_thread(_file_packed, body), _PACKED
    if len(body) > _IN_THREAD:
        return await asyncio.to_thread(gzip.compress, body, _LEVEL, mtime=0), _PACKED
    return gzip.compress(body, _LEVEL, mtime=0), _PACKED


@lru_cache(maxsize=_FILES_KEPT)
def _file_packed(body: bytes) -> bytes:
    """A file's body compressed as much as possible, once per run.

    Args:
        body: The file.

    Returns:
        Its gzip form.
    """
    return gzip.compress(body, _BEST, mtime=0)

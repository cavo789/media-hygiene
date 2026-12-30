"""Which network the page opens to: home, another one, or a VPN (0685).

`mh` remembers the home network by its router and opens the page by itself there only
(`mh_lan.ps1.j2`: nothing of it comes here, the container never knows the router). On
another network the page stays on the PC and its card asks (`LanProblem.OTHER`). The
answer ends the server with a code of its own; `mh` then starts it again, opened for
this session or for good. On a network opened for the session, the devices paired for
good at home are strangers unless the user said otherwise: `mh` tells it in
`MEDIA_HYGIENE_LAUNCHER_LAN_AWAY`.
"""

from __future__ import annotations

import json
import os
from enum import StrEnum
from http import HTTPStatus
from typing import TYPE_CHECKING, Final

from media_hygiene.cli.menu_entry import Doc
from media_hygiene.constants import ExitCode
from media_hygiene.docs.served import served_url
from media_hygiene.review.lan_address import vpn_asked
from media_hygiene.review.lan_paths import LAN_PATH
from media_hygiene.review.serving import json_response, refused_write
from media_hygiene.services.next_command import LAUNCHER_VARIABLE

if TYPE_CHECKING:
    from media_hygiene.review.ending import Ending
    from media_hygiene.review.http import Request, Response

LAN_AWAY_VARIABLE: Final = f"{LAUNCHER_VARIABLE}_LAN_AWAY"
OPEN_PATH: Final = f"{LAN_PATH}/open"  # the PC's answer to the card's question
AWAY_DOC: Final = Doc(
    "commands/home/",
    "#seeing-your-photos-away-from-home",
    "#voir-vos-photos-hors-de-chez-vous",
)
# What the card's buttons send, and the code the server ends with for `mh`.
ANSWERS: Final = {
    "once": ExitCode.LAN_ONCE,
    "paired": ExitCode.LAN_PAIRED,
    "home": ExitCode.LAN_HOME,
}


class Away(StrEnum):
    """A network opened for this session only, not remembered as home."""

    NEW = "new"  # the devices paired at home must type this run's code
    PAIRED = "paired"  # the user said they are accepted


def away() -> Away | None:
    """Tell whether the page is open to another network than home.

    Returns:
        How; None at home, or without `mh --lan`. An unknown word is the strict one.
    """
    given = os.environ.get(LAN_AWAY_VARIABLE, "").strip()
    if not given:
        return None
    return Away.PAIRED if given == Away.PAIRED else Away.NEW


def where_shown() -> dict[str, object]:
    """What the PC's card says of the network, whatever its state.

    Returns:
        `away` (how, or empty), `vpn`, `awayHelp` (the chapter) and `open`, where the
        answer to the card's question goes.
    """
    return {
        "away": away() or "",
        "vpn": vpn_asked(),
        "awayHelp": served_url(AWAY_DOC),
        "open": OPEN_PATH,
    }


def open_answer(ending: Ending, request: Request) -> Response:
    """End the server with the user's answer, for `mh` to start it again.

    Args:
        ending: How the home page ends.
        request: The request, from the PC: `{"as": "once" | "paired" | "home"}`.

    Returns:
        200 once asked; 400 for another word, 405, 415 or 403 as any write.
    """
    refused = refused_write(request)
    if refused is not None:
        return refused
    try:
        code = ANSWERS[json.loads(request.body)["as"]]
    except ValueError, KeyError, TypeError:
        return json_response(HTTPStatus.BAD_REQUEST, {})
    ending.end(code)
    return json_response(HTTPStatus.OK, {"opening": True})

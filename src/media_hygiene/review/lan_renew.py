"""*Renew the certificate* on the PC's card of `mh --lan` (0680).

The card says what the authority the phones installed may vouch for, and until when. It
is renewed only here, by a click confirmed on the PC (`lan_pc`: the loopback only), as
every phone must then install the new one: never silently, never from a phone.
"""

from __future__ import annotations

import json
from datetime import UTC, datetime, timedelta
from http import HTTPStatus
from typing import TYPE_CHECKING, Final

from media_hygiene.review.lan_authority import active_authority, remove_replaced
from media_hygiene.review.lan_name import reachable_name, vouched_name
from media_hygiene.review.lan_paths import LAN_PATH
from media_hygiene.review.lan_tls import lan_folder, renew_authority
from media_hygiene.review.serving import json_response, refused_post

if TYPE_CHECKING:
    from media_hygiene.review.http import Request, Response
    from media_hygiene.review.lan import LanAccess

RENEW_PATH: Final = f"{LAN_PATH}/renew"
# The card warns this long before the authority itself ends (0854): each phone must then
# install a new one, which takes a visit to each of them.
WARN_BEFORE: Final = timedelta(days=60)


def authority_shown(lan: LanAccess) -> dict[str, object]:
    """What the PC's card says of the authority, read from the disk.

    Args:
        lan: The run's access.

    Returns:
        `authority`: its `id`, `limited` (home and Tailscale only), `ends` (a date),
        `ending` (soon, or over: to renew, 0854), `named` (the page by the PC's name)
        or `namable` (that name, once the authority is renewed: 0735) and `leftover`
        (a former key could not be deleted); `renew`: where to ask. Nothing without
        HTTPS.
    """
    folder = lan_folder() if lan.secure else None
    authority = None if folder is None else active_authority(folder)
    if folder is None or authority is None:
        return {}
    ends = authority.ends()
    shown = {
        "id": authority.fingerprint,
        "limited": authority.limited,
        "ends": ends.date().isoformat(),
        "ending": ends - datetime.now(UTC) < WARN_BEFORE,
        "leftover": not remove_replaced(folder),
    }
    name = reachable_name()
    if name and vouched_name(authority):
        shown["named"] = f"https://{name}:{lan.port}/"
    elif name:
        shown["namable"] = name
    return {"authority": shown, "renew": RENEW_PATH}


def renew_answer(lan: LanAccess, request: Request) -> Response:
    """Renew the authority the card shows, then what the disk holds.

    Args:
        lan: The run's access.
        request: The `POST`, from the loopback: `{"id": …}`, the authority shown.

    Returns:
        `authority_shown`; 409 when another one is in use by now (a second click, an
        old tab), 500 when the former one was kept, 400 for a bad body.
    """
    refused = refused_post(request)
    if refused is not None:
        return refused
    try:
        asked = json.loads(request.body)["id"]
    except ValueError, KeyError, TypeError:
        return json_response(HTTPStatus.BAD_REQUEST, {})
    folder = lan_folder() if lan.secure else None
    authority = None if folder is None else active_authority(folder)
    if folder is None or authority is None or authority.fingerprint != asked:
        return json_response(HTTPStatus.CONFLICT, authority_shown(lan))
    if not renew_authority(folder, lan.address):
        return json_response(HTTPStatus.INTERNAL_SERVER_ERROR, authority_shown(lan))
    return json_response(HTTPStatus.OK, authority_shown(lan))

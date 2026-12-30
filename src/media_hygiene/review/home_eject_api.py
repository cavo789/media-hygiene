"""`GET /api/eject`: the USB sticks the home page can release, one removed (0788).

`busy` says that the page works on the photos (its audit, its words, its faces): `mh`
asks it before it stops the server, for a stick to remove or a NAS that came back
(0787). The button itself is a step like the others, `mh eject E:` (`POST /api/step`).
The PC's alone: a phone is never told the drives (`lan_paths`).
"""

from __future__ import annotations

import asyncio
from http import HTTPStatus
from typing import TYPE_CHECKING, Final

from media_hygiene.review.serving import json_response
from media_hygiene.services.eject_state import ejecting, removable_drives

if TYPE_CHECKING:
    from pathlib import Path

    from media_hygiene.review.http import Response

EJECT_PATH: Final = "/api/eject"


async def eject_response(reports: Path, cache: Path | None, *, busy: bool) -> Response:
    """Say it.

    Args:
        reports: The reports folder, where `mh` says where the drive stands.
        cache: The cache mount point, where `mh` hands its folders; None: none handed.
        busy: The page works on the photos.

    Returns:
        `{"busy": …, "drives": ["E"], "drive": "E", "state": "released"}`, the last two
        empty when no drive is being removed.
    """
    drives = () if cache is None else await asyncio.to_thread(removable_drives, cache)
    said = await asyncio.to_thread(ejecting, reports)
    answer = {
        "busy": busy,
        "drives": list(drives),
        "drive": said.drive if said else "",
        "state": said.state.value if said else "",
    }
    return json_response(HTTPStatus.OK, answer)

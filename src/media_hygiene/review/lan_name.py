"""The PC's name on the home network, `<pc>.local`, beside its address (0735).

Windows answers for `<computer name>.local` by multicast DNS, so the page may keep one
address when the router gives the PC another one. `mh --lan` passes the computer's name;
the phones' authority vouches for that single name if it was made knowing it
(`lan_authority_make.limits`): one made before stays as the phones know it, until the
user renews it. Over a VPN (`mh --lan --vpn`) multicast DNS does not pass: no name.
"""

from __future__ import annotations

import os
import re
from typing import TYPE_CHECKING, Final

from media_hygiene.review.lan_address import vpn_asked
from media_hygiene.services.next_command import LAUNCHER_VARIABLE

if TYPE_CHECKING:
    from media_hygiene.review.lan_authority import Authority

LAN_NAME_VARIABLE: Final = f"{LAUNCHER_VARIABLE}_LAN_NAME"
_LABEL: Final = re.compile(r"[a-z0-9]([a-z0-9-]{0,61}[a-z0-9])?")  # RFC 1123


def pc_name() -> str:
    """The name Windows answers for on the home network.

    Returns:
        E.g. `desk.local`; empty without `mh --lan`, or for a computer's name that is
        not one label of letters, digits and hyphens.
    """
    given = os.environ.get(LAN_NAME_VARIABLE, "").strip().lower()
    return f"{given}.local" if _LABEL.fullmatch(given) else ""


def reachable_name() -> str:
    """The name a phone may open the page under in this run.

    Returns:
        `pc_name`; empty over a VPN.
    """
    return "" if vpn_asked() else pc_name()


def vouched_name(authority: Authority) -> str:
    """The name the page's certificate may hold.

    Args:
        authority: What signs it.

    Returns:
        `pc_name` when the authority vouches for it; empty when it was made without
        a name, or under the PC's former one.
    """
    name = pc_name()
    return name if name == authority.name else ""

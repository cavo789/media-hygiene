"""The PC's address on the home network `mh --lan` gives, when private (0269).

Only a private IPv4 address is taken: never the internet. `mh --lan --vpn` (0685) also
takes the address a private VPN gave the PC (Tailscale's range), for that launch only:
`mh` says so in the run's environment, nothing is written anywhere.
"""

from __future__ import annotations

import ipaddress
import os
from typing import Final

from media_hygiene.services.next_command import LAUNCHER_VARIABLE

LAN_ADDRESS_VARIABLE: Final = f"{LAUNCHER_VARIABLE}_LAN_ADDRESS"
LAN_VPN_VARIABLE: Final = f"{LAUNCHER_VARIABLE}_LAN_VPN"  # `mh --lan --vpn`: "1"
# The networks a home router uses (RFC 1918): the only addresses `mh` gives
# (`launcher_lan.PRIVATE_IPV4`) and the page opens on.
HOME_NETWORKS: Final = tuple(
    ipaddress.IPv4Network(network)
    for network in ("10.0.0.0/8", "172.16.0.0/12", "192.168.0.0/16")
)
# The addresses Tailscale gives (the shared range of RFC 6598; a mobile operator uses it
# too, so it is never taken unasked). The phones' authority vouches for them; the page
# opens on them under `mh --lan --vpn` only.
VPN_NETWORK: Final = ipaddress.IPv4Network("100.64.0.0/10")
VOUCHED_NETWORKS: Final = (*HOME_NETWORKS, VPN_NETWORK)


def is_home_address(address: str) -> bool:
    """Tell whether an address is one of a home network, where the page may open.

    Args:
        address: An IPv4 address.

    Returns:
        True within `HOME_NETWORKS`.
    """
    return any(ipaddress.IPv4Address(address) in network for network in HOME_NETWORKS)


def vpn_asked() -> bool:
    """Tell whether this launch is `mh --lan --vpn` (0685).

    Returns:
        True for this run only: the launcher says it at each launch.
    """
    return os.environ.get(LAN_VPN_VARIABLE, "").strip() == "1"


def may_open_on(address: str) -> bool:
    """Tell whether the page may open on an address in this run.

    Args:
        address: An IPv4 address.

    Returns:
        True for a home network's; for a VPN's under `mh --lan --vpn` only.
    """
    if is_home_address(address):
        return True
    return vpn_asked() and ipaddress.IPv4Address(address) in VPN_NETWORK


def private_address(text: str) -> str | None:
    """Accept a private IPv4 address only, never the internet.

    Args:
        text: The address `mh` found.

    Returns:
        It, or None for a public, loopback, link-local or malformed address, and for a
        VPN's without `mh --lan --vpn`.
    """
    try:
        address = ipaddress.IPv4Address(text.strip())
    except ValueError:
        return None
    if address in VPN_NETWORK:  # `is_private` is false there
        return str(address) if vpn_asked() else None
    if not address.is_private or address.is_loopback or address.is_link_local:
        return None
    return str(address)


def lan_address() -> str | None:
    """The address `mh --lan` gave, when it is one of a home network.

    Returns:
        It, or None without `mh --lan` or with an address refused.
    """
    return private_address(os.environ.get(LAN_ADDRESS_VARIABLE, ""))


def lan_refused() -> str | None:
    """The address `mh --lan` gave when it is refused, to say so.

    Returns:
        The address given, or None when none was given or it was accepted.
    """
    given = os.environ.get(LAN_ADDRESS_VARIABLE, "").strip()
    if not given or private_address(given) is not None:
        return None
    return given

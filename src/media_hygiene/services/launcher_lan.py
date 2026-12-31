r"""What `mh --lan` needs: its variables, the addresses it takes, its messages (0269).

`mh --lan` (PowerShell) runs the home page as `mh` alone does, its port published on the
PC's address on the home network too: a private IPv4 address of the adapter reaching
the router (`Get-NetIPConfiguration`), never every interface, never a public address.
It draws a secret for the run (`RandomNumberGenerator`, no `Add-Type`: 0257) from which
the page derives the pairing code and the phone's token (`review/lan.py`). Windows may
ask whether Docker Desktop may accept connections: on a private network only. The bash
`mh` refuses it: Docker under WSL publishes on Windows' own loopback.

`mh --lan --vpn` (0685) takes the address of the PC's own VPN instead (Tailscale or
WireGuard, told by the adapter), for that launch only: nothing is written, and without
the option an address of Tailscale's range stays refused. The home network is
remembered the first time by its router (`HOME_NETWORK_FILE`): on another one the page
stays on the PC until its card, or this console for the slideshow, is answered. What
identifies the router stays in that file: never shown, never given to the container.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Final

from media_hygiene.constants import ExitCode
from media_hygiene.paths.docker_run import Shell
from media_hygiene.paths.locations import LAN_POINT
from media_hygiene.review.doors import (
    LAN_CA_DOOR_PORT,
    LAN_CA_PORT,
    LAN_DOOR_PORT,
    LAN_DOOR_VARIABLE,
)
from media_hygiene.review.lan import LAN_SECRET_VARIABLE
from media_hygiene.review.lan_address import LAN_ADDRESS_VARIABLE, LAN_VPN_VARIABLE
from media_hygiene.review.lan_name import LAN_NAME_VARIABLE
from media_hygiene.review.lan_problem import LAN_PROBLEM_VARIABLE, LanProblem
from media_hygiene.review.lan_where import LAN_AWAY_VARIABLE, Away
from media_hygiene.services.launcher_lan_texts import (
    LAN_FLAG,
    VPN_FLAG,
    LanTexts,
    lan_texts,
)

# The commands whose page `--lan` opens to the home network: the home page (0269), the
# slideshow (0291, `mh slideshow --lan`, or chosen on a home page opened by `mh --lan`).
LAN_SHOWS: Final = ("slideshow",)
SECRET_BYTES: Final = 32
# In the user's home, mounted as `/lan`: the certificates, kept between runs (0430).
LAN_FOLDER: Final = "lan"
# The private IPv4 ranges (RFC 1918), for PowerShell's -match: a home network only.
PRIVATE_IPV4: Final = r"^(10\.|192\.168\.|172\.(1[6-9]|2[0-9]|3[01])\.)"
# The range Tailscale gives (100.64.0.0/10, RFC 6598), taken on a VPN's adapter only: a
# mobile operator gives the same range to its customers.
VPN_IPV4: Final = r"^100\.(6[4-9]|[7-9][0-9]|1[01][0-9]|12[0-7])\."
# In the descriptions of their adapters (`Tailscale Tunnel`, `WireGuard Tunnel`).
VPN_ADAPTERS: Final = "Tailscale|WireGuard"
# `$HOME\media-hygiene\<this>`: the routers of the home networks, one a line. Out of the
# `lan` folder, which the container sees.
HOME_NETWORK_FILE: Final = "home-network.txt"
# The network category Windows' firewall treats as untrusted (Get-NetConnectionProfile).
PUBLIC_CATEGORY: Final = "Public"


@dataclass(frozen=True, slots=True)
class LanCommand:  # pylint: disable=too-many-instance-attributes  # one per template value
    """What the scripts need to run, or refuse, `mh --lan`."""

    flag: str
    vpn_flag: str  # 0685
    vpn: str  # the variable saying this launch is on a VPN
    vpn_private: str  # the addresses it may have besides `private`
    vpn_adapters: str
    away: str  # the variable naming how another network than home is opened
    aways: type[Away]
    home_file: str  # the home networks remembered, on the PC
    codes: type[ExitCode]  # the page's answers on another network
    shows: tuple[str, ...]  # `mh <command> --lan`; their page and home's published
    address: str  # the variable naming the PC's address
    name: str  # the variable naming the PC, for `<pc>.local` (0735)
    secret: str  # the variable holding the run's secret
    door: str  # the variable naming the home network's door in the container (0384)
    door_port: int  # that door: the home network publish reaches it, never the PC's
    ca_port: int  # the plain HTTP door's port on the PC's address: the authority (0430)
    ca_door_port: int  # that door in the container
    folder: str  # the certificates' folder on the PC
    point: str  # where it is mounted
    problem: str  # the variable naming what keeps a phone away (0367)
    problems: type[LanProblem]
    secret_bytes: int
    private: str
    public: str
    texts: LanTexts


def lan_command() -> LanCommand:
    """Gather what `mh --lan` needs, its messages translated.

    Returns:
        The variables, the patterns and the messages.
    """
    return LanCommand(
        flag=LAN_FLAG,
        vpn_flag=VPN_FLAG,
        vpn=LAN_VPN_VARIABLE,
        vpn_private=VPN_IPV4,
        vpn_adapters=VPN_ADAPTERS,
        away=LAN_AWAY_VARIABLE,
        aways=Away,
        home_file=Shell.POWERSHELL.home_folder(HOME_NETWORK_FILE),
        codes=ExitCode,
        shows=LAN_SHOWS,
        address=LAN_ADDRESS_VARIABLE,
        name=LAN_NAME_VARIABLE,
        secret=LAN_SECRET_VARIABLE,
        door=LAN_DOOR_VARIABLE,
        door_port=LAN_DOOR_PORT,
        ca_port=LAN_CA_PORT,
        ca_door_port=LAN_CA_DOOR_PORT,
        folder=Shell.POWERSHELL.home_folder(LAN_FOLDER),
        point=LAN_POINT.as_posix(),
        problem=LAN_PROBLEM_VARIABLE,
        problems=LanProblem,
        secret_bytes=SECRET_BYTES,
        private=PRIVATE_IPV4,
        public=PUBLIC_CATEGORY,
        texts=lan_texts(),
    )

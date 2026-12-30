"""What `mh --lan` says in Windows PowerShell (0269), `--vpn` and away (0685)."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Final

from media_hygiene.i18n import _
from media_hygiene.services.launcher_phone_say import say
from media_hygiene.services.next_command import LAUNCHER_FUNCTION

LAN_FLAG: Final = "--lan"
VPN_FLAG: Final = "--vpn"  # with `--lan`: at each launch, never a setting (0685)
_COMMAND: Final = f"{LAUNCHER_FUNCTION} {LAN_FLAG}"
VPN_COMMAND: Final = f"{_COMMAND} {VPN_FLAG}"


@dataclass(frozen=True, slots=True)
class LanTexts:  # pylint: disable=too-many-instance-attributes  # one per message
    """The messages of `mh --lan`, ready to sit inside double quotes."""

    none: str  # no private address found
    opening: str  # holds `${address}`
    firewall: str  # Windows may ask about Docker Desktop
    public: str  # the network is "Public" for Windows
    windows: str  # the bash `mh`: PowerShell only
    no_vpn: str  # `--vpn`, no VPN connected
    opening_vpn: str  # holds `${address}`
    opening_away: str  # another network than home, opened; holds `${address}`
    remembered: str  # the first time: this network is home
    other: str  # another network than home: the page's card asks
    ask: str  # the same for the slideshow, asked in the console
    not_kept: str  # its router cannot be read or written: opened this time only
    tip: str  # `mh` alone: a phone of the home Wi-Fi may open the page too


def lan_texts() -> LanTexts:
    """Translate the messages of `mh --lan`.

    Returns:
        Them, their fields as PowerShell variables.
    """
    return LanTexts(
        none=say(
            _(
                "{command}: this PC has no address on a home network (Wi-Fi or "
                "cable to a router): the page stays on this PC. Away from home, "
                "through your own VPN: {vpn}."
            )
            .replace("{command}", _COMMAND)
            .replace("{vpn}", VPN_COMMAND)
        ),
        opening=say(
            _(
                "The home page opens to the phones of the home network too, at "
                "{address}, until mh stops. Never the internet."
            ),
            "address",
        ),
        firewall=say(
            _(
                "Windows may ask whether Docker Desktop may accept connections: "
                "allow it on private networks only."
            )
        ),
        public=say(
            _(
                "Windows counts this network as public: its firewall blocks the "
                "phone. On a home network, set it to private in Windows' Settings "
                "(Network and Internet)."
            )
        ),
        tip=say(
            _("💡 On a phone of the home Wi-Fi too: {command}").replace(
                "{command}", _COMMAND
            )
        ),
        windows=say(
            _("{command} works in Windows PowerShell only, for now.").replace(
                "{command}", _COMMAND
            )
        ),
        **_where_texts(),
    )


def _where_texts() -> dict[str, str]:
    """The messages of `--vpn` and of another network than home (0685).

    Returns:
        By field of `LanTexts`.
    """
    return {
        "no_vpn": say(
            _(
                "{command}: no VPN is connected on this PC (Tailscale or WireGuard): "
                "connect it, then type the command again. The page stays on this PC."
            ).replace("{command}", VPN_COMMAND)
        ),
        "opening_vpn": say(
            _(
                "The home page opens to the devices of your VPN, at {address}, for "
                "this launch only. Never forward a port of your router to mh."
            ),
            "address",
        ),
        "opening_away": say(
            _(
                "The page opens to this network, which is not your home, at {address}, "
                "until mh stops."
            ),
            "address",
        ),
        "remembered": say(
            _(
                "This network is remembered as your home: on another one, mh asks "
                "before opening its page to it."
            )
        ),
        "other": say(
            _(
                "This is not your home network: the page stays on this PC, its card "
                "On your phone asks whether to open it here."
            )
        ),
        "ask": say(
            _(
                "This is not your home network. Open the page to it, for this time "
                "only? (y/N)"
            )
        ),
        "not_kept": say(
            _(
                "This network could not be remembered: the page opens to it this time "
                "only."
            )
        ),
    }

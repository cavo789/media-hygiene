"""The texts of the home network switches on the home page (0605)."""

from __future__ import annotations

from media_hygiene.i18n import _
from media_hygiene.review.lan_activity import ACTIVITY_DAYS
from media_hygiene.review.lan_phone_care import EXPIRY_DAYS


def lan_switch_texts() -> dict[str, str]:
    """The texts of the two switches, each with the consequence of its state.

    Returns:
        By key, in the language in use.
    """
    return {
        "lanSwitchTitle": _("Phones on the home Wi-Fi"),
        "lanSwitchOn": _("Open this page to phones"),
        "lanSwitchOnYes": _(
            "On: a phone on the same Wi-Fi can open this page after typing a code. "
            "Never the internet."
        ),
        "lanSwitchOnNo": _("Off: this page stays on this PC only."),
        "lanSwitchOriginals": _("Phones may download the originals"),
        "lanSwitchOriginalsYes": _(
            "On: a paired phone downloads photos and videos at full size, GPS "
            "position included. It never changes anything."
        ),
        "lanSwitchOriginalsNo": _(
            "Off: a paired phone sees the previews only, never the originals."
        ),
        "lanSwitchFailed": _("The settings could not be saved in config.toml."),
        "lanSwitchSaved": _("Saved in config.toml, read back from the disk."),
    }


def lan_pairing_texts() -> dict[str, str]:
    """The texts of the pairing's report on the PC's card (0681).

    Returns:
        By key, in the language in use.
    """
    return {
        "lanAttempt": _("⚠ {count} wrong codes from {address} at {time}"),
        "lanRefused": _(
            "⛔ {count} connections refused from {address} at {time}: too many at "
            "once from that device."
        ),
        "lanClosed": _(
            "Too many wrong codes: pairing is closed, the phones already paired "
            "stay paired."
        ),
        "lanReopen": _("Open pairing again"),
        "lanReopened": _("New code: the previous one opens nothing any more."),
        "lanSeen": _("It was me"),
        "lanNewTitle": _("Paired during this run"),
        "lanNewPaired": _("A new device is paired: {name} at {time}."),
        **lan_device_texts(),
        **lan_certificate_texts(),
        **lan_where_texts(),
    }


def lan_where_texts() -> dict[str, str]:
    """The texts of the network the page opens to on the PC's card (0367, 0685).

    Returns:
        By key, in the language in use.
    """
    return {
        "lanNone": _(
            "No home network found: the phone cannot open this page. Away from home, "
            "through your own VPN: mh --lan --vpn."
        ),
        "lanPublic": _(
            "Windows counts this Wi-Fi as public: its firewall blocks the phone. "
            "Settings > Network & Internet > Wi-Fi > Private network."
        ),
        "lanNoVpn": _(
            "No VPN connected on this PC (Tailscale or WireGuard): connect it, then "
            "type mh --lan --vpn again. This page stays on this PC only."
        ),
        "lanOther": _(
            "This is not your home network: this page stays on this PC only. Open it "
            "to this network too?"
        ),
        "lanAccept": _("Accept the devices paired at home without a code"),
        "lanOnce": _("Open for this session only"),
        "lanHome": _("This is my home: open here each time"),
        "lanOpening": _("The page comes back in a few seconds, open to this network."),
        "lanAway": _(
            "🧳 Open to a network that is not your home, until mh stops. The devices "
            "paired at home must type this code."
        ),
        "lanAwayPaired": _(
            "🧳 Open to a network that is not your home, until mh stops. The devices "
            "paired at home are accepted."
        ),
        "lanVpn": _(
            "🔐 Open through your VPN, for this launch only: the phone needs the same "
            "VPN on, over any Wi-Fi or mobile data."
        ),
        "lanOpenVpn": _("With the VPN on, open:"),
        "lanAwayHelp": _("Seeing your photos away from home"),
    }


def lan_device_texts() -> dict[str, str]:
    """The texts of the devices paired for good on the PC's card (0683).

    Returns:
        By key, in the language in use.
    """
    return {
        "lanRename": _("Rename"),
        "lanRenamed": _("Name saved, read back from the disk."),
        "lanDevice": _("Paired on {paired} · last seen {seen} · {address}"),
        "lanNeverSeen": _("not yet"),
        "lanTv": _("TV"),
        "lanGuest": _("Guest until {until}: the albums chosen for guests only"),
        "lanActivity": _(
            "Last {days} days: {pages} pages opened, {pictures} pictures viewed "
            "(last on {day})"
        ).replace("{days}", str(ACTIVITY_DAYS)),
        "lanNoActivity": _("Last {days} days: nothing opened").format(
            days=ACTIVITY_DAYS
        ),
        "lanExpired": _(
            "Forgotten at this start, unseen for {days} days: {names}"
        ).replace("{days}", str(EXPIRY_DAYS)),
        "lanForgetAll": _("Forget every device"),
        # 0684: which code the card shows, family or guests
        "lanFamilyCode": _("👪 Family: the whole library"),
        "lanGuestCode": _("🧳 Guest: the albums ticked Show to guests, nothing else"),
        "lanGuestUntil": _(  # 0709
            "🌙 A guest sees them until midnight tonight; tomorrow it types the "
            "guests' code again."
        ),
        "lanForgetSure": _(
            "Forget all {count} devices? Each one must type a code again to open "
            "this page."
        ),
        "lanForgetYes": _("Yes, forget them all"),
        "lanForgotAll": _("Every device is forgotten, read back from the disk."),
    }


def lan_certificate_texts() -> dict[str, str]:
    """The texts of the phones' certificate on the PC's card (0680).

    Returns:
        By key, in the language in use.
    """
    return {
        "lanCaLimited": _(
            "🔒 The phones' certificate vouches for home and Tailscale "
            "addresses only, never a website. Until {date}."
        ),
        "lanNamed": _(
            "The same page by this PC's name, even when its address changes: {url} "
            "(iPhone, Android 12 or later; the code is asked once under that name)."
        ),
        "lanNamable": _(
            "Renewed, the certificate also lets the phones open this page as {name}, "
            "even when the PC's address changes."
        ),
        "lanCaEnding": _(
            "⚠ The phones' certificate ends on {date}: after it, no phone opens this "
            "page. Renew it, then install the new one on each phone."
        ),
        "lanCaFormer": _(
            "⚠ The phones' certificate was made by an earlier version: whoever stole "
            "its key could imitate any website to your phones, until {date}. A renewed "
            "one vouches for home and Tailscale addresses only."
        ),
        "lanCaLeftover": _(
            "⚠ The former key could not be deleted: delete the file ca.key of the "
            "folder media-hygiene\\lan, or the authority folder with the lower number."
        ),
        "lanRenew": _("Renew the certificate"),
        "lanRenewSure": _(
            "Each phone must install the new certificate: until then, its browser "
            "shows a warning instead of this page. The phones stay paired."
        ),
        "lanRenewAndroid": _(
            "Android: Settings, search for User certificates (or Trusted credentials > "
            "User), remove Media Hygiene (this PC)."
        ),
        "lanRenewIphone": _(
            "iPhone, iPad: Settings > General > VPN and device management, remove the "
            "profile Media Hygiene (this PC)."
        ),
        "lanRenewThen": _("Then install the new one on each phone, from {url}"),
        "lanRenewYes": _("Yes, renew it"),
        "lanRenewed": _(
            "Certificate renewed, read back from the disk: now install it on each "
            "phone."
        ),
        "lanRenewFailed": _("Not renewed: the phones' certificate stays as it was."),
    }

"""The certificates of the home network's door: a local authority, then HTTPS (0430).

A phone installs an app (0432) only from a secure page. `mh --lan` mounts a folder of
the user's home as `/lan` (`Locations.lan_dir`, never `/config`, never `/cache`: a cache
restored would force installing the authority again on every phone). The first time,
an authority is created there (`lan_authority`: limited addresses, 0680); a server
certificate signed by it names the PC's address. When the address changes, or
the server certificate nears its end (0854), it alone is issued again: the phones keep
trusting the authority, which is renewed only when the user asks on the PC
(`renew_authority`). `openssl`, already in the image, makes them (+0 bytes, measured
2026-10-27; `cryptography` would add 16 MB). Without the
folder or `openssl`, the door stays plain HTTP, as before.
"""

from __future__ import annotations

import contextlib
import os
import ssl
import subprocess  # its errors only: `lan_openssl` runs openssl
from functools import cache
from typing import TYPE_CHECKING

from media_hygiene.paths.locations import Locations
from media_hygiene.review.lan_address import may_open_on
from media_hygiene.review.lan_authority import (
    SERVER_CERT,
    SERVER_KEY,
    Authority,
    active_authority,
    remove_replaced,
)
from media_hygiene.review.lan_authority_make import draft_authority, put_in_use
from media_hygiene.review.lan_server_cert import (
    is_due,
    issue_server,
    issued_for,
    subject,
)

if TYPE_CHECKING:
    from pathlib import Path


def certificates(folder: Path, address: str) -> bool:
    """Make sure the folder holds the authority and a certificate for the address.

    Args:
        folder: The `/lan` folder.
        address: The PC's address on the home network, or of its VPN (0685).

    Returns:
        True when both are there; False without the folder, when `openssl` failed, or
        for an address the page may not open on.
    """
    try:
        remove_replaced(folder)  # a renewal cut short
        authority = active_authority(folder)
        if (authority is None or authority.limited) and not may_open_on(address):
            return False
        if authority is None:
            _new_authority(folder, address)
        elif _is_stale(authority, address):
            issue_server(authority, address)
    except OSError, subprocess.SubprocessError:
        return False
    return True


def _is_stale(authority: Authority, address: str) -> bool:
    """Tell whether the server certificate is to be issued again.

    Args:
        authority: What signed it.
        address: The PC's address now.

    Returns:
        True when it names another address or name, or nears its end.
    """
    return issued_for(authority.folder) != subject(authority, address) or is_due(
        authority
    )


def _new_authority(folder: Path, address: str) -> None:
    """Make an authority and its server certificate, prove them, put them in use.

    Args:
        folder: The `/lan` folder.
        address: The PC's address on the home network.
    """
    draft = draft_authority(folder)
    issue_server(draft, address)
    _load(ssl.create_default_context(ssl.Purpose.CLIENT_AUTH), draft)  # read back
    put_in_use(folder, draft)


def renew_authority(folder: Path, address: str) -> bool:
    """Replace the authority, asked by the user: each phone must install the new one.

    The former one works until the new one is written whole; its key is then deleted.
    The door already open presents the new certificate from its next connection on.

    Args:
        folder: The `/lan` folder.
        address: The PC's address on the home network.

    Returns:
        True when the new one is in use; False when the former one was kept.
    """
    if not may_open_on(address):
        return False
    try:
        _new_authority(folder, address)
    except OSError, subprocess.SubprocessError:
        return False
    with contextlib.suppress(OSError):  # else presented at the next start
        server_context(folder)
    remove_replaced(folder)
    return True


@cache
def _door_context(_folder: Path) -> ssl.SSLContext:
    """The one TLS context of a folder's door, so that a renewal reaches it.

    Args:
        _folder: The `/lan` folder.

    Returns:
        The context, without a certificate the first time.
    """
    return ssl.create_default_context(ssl.Purpose.CLIENT_AUTH)


def _load(context: ssl.SSLContext, authority: Authority) -> None:
    """Load the server certificate, which proves its key matches.

    Args:
        context: Where to load it.
        authority: What signed it.
    """
    folder = authority.folder
    context.load_cert_chain(folder / SERVER_CERT, folder / SERVER_KEY)


def server_context(folder: Path) -> ssl.SSLContext:
    """The TLS settings of the home network's door.

    Args:
        folder: The `/lan` folder, its certificates made.

    Returns:
        A server context with the server certificate of the authority in use.
    """
    context = _door_context(folder)
    authority = active_authority(folder)
    if authority is not None:
        _load(context, authority)
    return context


def lan_folder() -> Path | None:
    """The `/lan` folder, when `mh --lan` mounted it.

    Returns:
        It, or None when it is not a folder this process may write to.
    """
    folder = Locations().lan_dir
    return folder if folder.is_dir() and os.access(folder, os.W_OK) else None


def secure_door(address: str) -> ssl.SSLContext | None:
    """The TLS settings for the address, the certificates made when needed.

    Args:
        address: The PC's address on the home network.

    Returns:
        The context; None when the door stays plain HTTP.
    """
    folder = lan_folder()
    if folder is None or not certificates(folder, address):
        return None
    try:
        return server_context(folder)
    except OSError, ssl.SSLError:
        return None

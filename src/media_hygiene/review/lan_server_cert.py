"""The certificate of the home network's page, signed for the PC's address (0430).

With `<pc>.local` beside it when the authority vouches for that name (0735).

Issued again when the address changes, and before it ends (0854): the phones trust the
authority, which stays the same, so nothing is installed again. It never outlives the
authority: a new certificate would then end no later, and none is issued.
"""

from __future__ import annotations

import contextlib
import ssl
import subprocess  # its errors only: `lan_openssl` runs openssl
from datetime import UTC, datetime, timedelta
from typing import TYPE_CHECKING, Final

from media_hygiene.review.lan_authority import (
    SERVER_CERT,
    SERVER_FOR,
    SERVER_KEY,
    Authority,
)
from media_hygiene.review.lan_name import vouched_name
from media_hygiene.review.lan_openssl import NEW_KEY, openssl

if TYPE_CHECKING:
    from pathlib import Path

SERVER_DAYS: Final = 825  # the longest iOS accepts for a server certificate
# Issued again at a start this near its end (0854): `mh` may stay unused for weeks.
RENEW_BEFORE: Final = timedelta(days=60)
_DAY: Final = timedelta(days=1)  # openssl counts in whole days
# Never the address: a validator takes a name of digits and dots for a DNS name, which
# the authority refuses.
SERVER_NAME: Final = "Media Hygiene (home page)"


def _days(authority: Authority) -> int:
    """How long a certificate signed now lasts, never beyond its authority.

    Args:
        authority: What signs it.

    Returns:
        `SERVER_DAYS`, or the whole days the authority has left. At least 1, the least
        openssl takes: an authority that has ended is refused by the phones anyway.
    """
    left = (authority.ends() - datetime.now(UTC)).days
    return max(1, min(SERVER_DAYS, left))


def issue_server(authority: Authority, address: str) -> None:
    """Sign a server certificate for the address with the authority.

    Args:
        authority: What signs it.
        address: The PC's address on the home network.
    """
    folder = authority.folder
    certificate, key = authority.signer
    name = vouched_name(authority)
    names = f"IP:{address},DNS:{name}" if name else f"IP:{address}"
    openssl(
        folder,
        (
            *("req", "-x509", *NEW_KEY),
            *("-keyout", f"{SERVER_KEY}.new", "-out", f"{SERVER_CERT}.new"),
            *("-days", str(_days(authority)), "-subj", f"/CN={SERVER_NAME}"),
            *("-CA", certificate, "-CAkey", key),
            *("-addext", f"subjectAltName={names}"),
            *("-addext", "extendedKeyUsage=serverAuth"),
            *("-addext", "basicConstraints=critical,CA:FALSE"),
            *("-addext", "keyUsage=critical,digitalSignature"),
        ),
    )
    if authority.limited:  # a phone knows the root only: the issuer is sent with it
        with (folder / f"{SERVER_CERT}.new").open("ab") as chain:
            chain.write((folder / certificate).read_bytes())
    (folder / f"{SERVER_KEY}.new").chmod(0o600)
    (folder / f"{SERVER_KEY}.new").replace(folder / SERVER_KEY)
    (folder / f"{SERVER_CERT}.new").replace(folder / SERVER_CERT)
    (folder / SERVER_FOR).write_text(subject(authority, address), encoding="utf-8")


def subject(authority: Authority, address: str) -> str:
    """What a server certificate signed now names, to tell when to issue it again.

    Args:
        authority: What signs it.
        address: The PC's address on the home network.

    Returns:
        The address, then the name the authority vouches for, if any (0735).
    """
    return f"{address} {vouched_name(authority)}".rstrip()


def issued_for(folder: Path) -> str:
    """The address, and the name, the server certificate was issued for.

    Args:
        folder: The authority's folder.

    Returns:
        It, or "" when there is none yet.
    """
    if not (folder / SERVER_CERT).is_file() or not (folder / SERVER_KEY).is_file():
        return ""
    with contextlib.suppress(OSError):
        return (folder / SERVER_FOR).read_text(encoding="utf-8").strip()
    return ""


def server_ends(folder: Path) -> datetime | None:
    """When the server certificate ends.

    Args:
        folder: The authority's folder.

    Returns:
        The end written in it; None when it cannot be read.
    """
    try:
        said = openssl(folder, ("x509", "-in", SERVER_CERT, "-noout", "-enddate"))
        seconds = ssl.cert_time_to_seconds(said.decode().strip().partition("=")[2])
    except subprocess.SubprocessError, ValueError:
        return None
    return datetime.fromtimestamp(seconds, UTC)


def is_due(authority: Authority) -> bool:
    """Tell whether the server certificate is to be issued again, whatever the address.

    Args:
        authority: What signed it.

    Returns:
        True when it ends within `RENEW_BEFORE` and a new one would last longer, or
        when it cannot be read.
    """
    ends = server_ends(authority.folder)
    if ends is None:
        return True
    soon = ends - datetime.now(UTC) < RENEW_BEFORE
    return soon and authority.ends() - ends > _DAY

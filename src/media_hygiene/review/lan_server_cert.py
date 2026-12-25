"""The certificate of the home network's page, signed for the PC's address (0430)."""

from __future__ import annotations

import contextlib
from typing import TYPE_CHECKING, Final

from media_hygiene.review.lan_authority import (
    SERVER_CERT,
    SERVER_FOR,
    SERVER_KEY,
    Authority,
)
from media_hygiene.review.lan_openssl import NEW_KEY, openssl

if TYPE_CHECKING:
    from pathlib import Path

SERVER_DAYS: Final = 825  # the longest iOS accepts for a server certificate
# Never the address: a validator takes a name of digits and dots for a DNS name, which
# the authority refuses.
SERVER_NAME: Final = "Media Hygiene (home page)"


def issue_server(authority: Authority, address: str) -> None:
    """Sign a server certificate for the address with the authority.

    Args:
        authority: What signs it.
        address: The PC's address on the home network.
    """
    folder = authority.folder
    certificate, key = authority.signer
    openssl(
        folder,
        (
            *("req", "-x509", *NEW_KEY),
            *("-keyout", f"{SERVER_KEY}.new", "-out", f"{SERVER_CERT}.new"),
            *("-days", str(SERVER_DAYS), "-subj", f"/CN={SERVER_NAME}"),
            *("-CA", certificate, "-CAkey", key),
            *("-addext", f"subjectAltName=IP:{address}"),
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
    (folder / SERVER_FOR).write_text(address, encoding="utf-8")


def named_address(folder: Path) -> str:
    """The address the server certificate was issued for.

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

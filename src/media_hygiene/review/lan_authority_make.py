"""Make an authority limited to private networks, in a draft put in use whole (0680).

`lan_authority` says why there is a root without a key and an issuer below it.
"""

from __future__ import annotations

import shutil
from typing import TYPE_CHECKING, Final

from media_hygiene.review.lan_address import VOUCHED_NETWORKS
from media_hygiene.review.lan_authority import (
    CA_CERT,
    ISSUER_CERT,
    ISSUER_KEY,
    NAMED,
    REPLACES,
    Authority,
    active_authority,
    numbered,
)
from media_hygiene.review.lan_name import pc_name
from media_hygiene.review.lan_openssl import NEW_KEY, STDIN, key_in_memory, openssl

if TYPE_CHECKING:
    from pathlib import Path

CA_NAME: Final = "Media Hygiene (this PC)"
ISSUER_NAME: Final = "Media Hygiene (home and Tailscale only)"
CA_DAYS: Final = 1825  # five years; the PC's card and the phone's page say the end
DRAFT: Final = ".authority.new"
# One DNS name that never exists (RFC 2606) is permitted: every other one is refused.
# With addresses alone, RFC 5280 would leave the DNS names free.
_NO_NAME: Final = "media-hygiene.invalid"
_SIGNS: Final = ("-addext", "keyUsage=critical,keyCertSign,cRLSign")


def limits(name: str) -> str:
    """What an authority may vouch for: the private networks, and one name at most.

    Args:
        name: The PC's own `<pc>.local` (0735), or empty.

    Returns:
        The extension, as openssl reads it.
    """
    networks = [
        f"permitted;IP:{n.network_address}/{n.netmask}" for n in VOUCHED_NETWORKS
    ]
    names = [f"permitted;DNS:{one}" for one in (_NO_NAME, name) if one]
    return "nameConstraints=critical," + ",".join(networks + names)


def draft_authority(folder: Path) -> Authority:
    """Make a new authority in the draft folder; the one in use is not touched.

    Args:
        folder: The `/lan` folder.

    Returns:
        The draft, for `put_in_use`.
    """
    draft = folder / DRAFT
    if draft.exists():  # left by a crash: no phone ever saw it
        shutil.rmtree(draft)
    draft.mkdir(mode=0o700)
    name = pc_name()
    (draft / NAMED).write_text(name, encoding="utf-8")
    days = ("-days", str(CA_DAYS), *_SIGNS, "-addext", limits(name))
    root = key_in_memory(folder)  # signs the issuer below, then is forgotten
    openssl(
        draft,
        (
            *("req", "-x509", "-new", "-key", STDIN, "-out", CA_CERT, *days),
            *("-subj", f"/CN={CA_NAME}"),
            *("-addext", "basicConstraints=critical,CA:TRUE,pathlen:1"),
        ),
        root,
    )
    openssl(
        draft,
        (
            *("req", "-x509", *NEW_KEY, *days),
            *("-keyout", ISSUER_KEY, "-out", ISSUER_CERT),
            *("-subj", f"/CN={ISSUER_NAME}", "-CA", CA_CERT, "-CAkey", STDIN),
            *("-addext", "basicConstraints=critical,CA:TRUE,pathlen:0"),
        ),
        root,
    )
    (draft / ISSUER_KEY).chmod(0o600)
    return Authority(draft, limited=True)


def put_in_use(folder: Path, draft: Authority) -> Authority:
    """Put a draft written whole in use, in one rename.

    Args:
        folder: The `/lan` folder.
        draft: The new authority, its page's certificate made.

    Returns:
        It, in its folder.
    """
    former = active_authority(folder)
    if former is not None and not former.limited:
        (draft.folder / REPLACES).write_text(former.fingerprint, encoding="utf-8")
    number = max(numbered(folder), default=0) + 1
    final = draft.folder.rename(folder / f"authority-{number}")
    return Authority(final, limited=True)

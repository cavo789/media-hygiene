"""The authority phones install for `mh --lan`: limited addresses only (0680).

Until 0.5 `ca.key`, in the `/lan` folder, was the key of what each phone trusts: stolen,
it could sign for any website, for 20 years. A limit written in the installed
certificate alone is not enough: RFC 5280 leaves a validator free to ignore it there,
and Android's do (read in the sources of Chromium `trust_store_android.cc` and Conscrypt
`TrustManagerImpl.java`, 2026-12-25; no phone tried). So there are two certificates:

- `ca.crt`, the root a phone installs. Its key is drawn in memory, signs the issuer and
  is forgotten: it is never on a disk, nobody can steal it;
- `issuer.crt`, whose key `issuer.key` stays on the PC and signs the page's certificate.
  Its name constraints (home and Tailscale addresses, `lan_address.VOUCHED_NETWORKS`,
  no DNS name but the PC's own `<pc>.local`, 0735) are below the root, where every
  validator must apply them.

Each authority is a folder, `authority-<n>`, written whole in a draft then renamed: the
highest number is the one in use, a crash leaves the previous one. An authority of
before (`ca.crt` and `ca.key` at the top) keeps working until the user renews it.
"""

from __future__ import annotations

import contextlib
import hashlib
import re
import shutil
import ssl
from dataclasses import dataclass
from datetime import UTC, datetime
from typing import TYPE_CHECKING, Final

if TYPE_CHECKING:
    from pathlib import Path

CA_CERT: Final = "ca.crt"  # what a phone installs
CA_KEY: Final = "ca.key"  # an authority of before 0680 only; never served
ISSUER_CERT: Final = "issuer.crt"
ISSUER_KEY: Final = "issuer.key"  # never served
SERVER_CERT: Final = "server.crt"  # the page's, then the issuer's
SERVER_KEY: Final = "server.key"
SERVER_FOR: Final = "server.address"  # the address (and name) it was issued for
NAMED: Final = "authority.name"  # the one DNS name it vouches for (0735)
REPLACES: Final = "replaces"  # the SHA-256 of the former `ca.crt`, top of the folder
_FOLDER: Final = re.compile(r"authority-(\d+)")
_PARTS: Final = (CA_CERT, ISSUER_CERT, ISSUER_KEY)  # a folder without one is not used
_FORMER: Final = (CA_KEY, SERVER_KEY, SERVER_CERT, SERVER_FOR, CA_CERT)


@dataclass(frozen=True, slots=True)
class Authority:
    """An authority on the disk: its folder, and whether it is limited to a home."""

    folder: Path
    limited: bool  # to `VOUCHED_NETWORKS`; False for one of before 0680

    @property
    def ca_cert(self) -> Path:
        """What a phone installs.

        Returns:
            The path of `ca.crt`.
        """
        return self.folder / CA_CERT

    @property
    def signer(self) -> tuple[str, str]:
        """What signs the page's certificate.

        Returns:
            The certificate's name and its key's, in the folder.
        """
        return (ISSUER_CERT, ISSUER_KEY) if self.limited else (CA_CERT, CA_KEY)

    @property
    def fingerprint(self) -> str:
        """The SHA-256 of `ca.crt`, to tell one authority from another.

        Returns:
            64 hexadecimal digits.
        """
        return hashlib.sha256(self.ca_cert.read_bytes()).hexdigest()

    @property
    def name(self) -> str:
        """The one DNS name it vouches for, `<pc>.local` (0735).

        Returns:
            It; empty for an authority made without one.
        """
        if not self.limited:
            return ""
        with contextlib.suppress(OSError):
            return (self.folder / NAMED).read_text(encoding="utf-8").strip()
        return ""

    def ends(self) -> datetime:
        """When the phones stop trusting it.

        Returns:
            The end written in `ca.crt`.
        """
        context = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
        context.load_verify_locations(self.ca_cert)
        (certificate,) = context.get_ca_certs()
        seconds = ssl.cert_time_to_seconds(str(certificate["notAfter"]))
        return datetime.fromtimestamp(seconds, UTC)


def numbered(folder: Path) -> dict[int, Path]:
    """The `authority-<n>` folders.

    Args:
        folder: The `/lan` folder.

    Returns:
        Them, by number.
    """
    found = ((_FOLDER.fullmatch(path.name), path) for path in folder.iterdir())
    return {int(name[1]): path for name, path in found if name and path.is_dir()}


def _current(folders: dict[int, Path]) -> int | None:
    """The authority made last, of those whose files are all there.

    Args:
        folders: The `authority-<n>` folders.

    Returns:
        Its number, or None.
    """
    whole = (
        number
        for number, path in folders.items()
        if all((path / part).is_file() for part in _PARTS)
    )
    return max(whole, default=None)


def active_authority(folder: Path) -> Authority | None:
    """The authority in use.

    Args:
        folder: The `/lan` folder.

    Returns:
        The last one made, one of before 0680 when there is no other, or None.
    """
    folders = numbered(folder)
    current = _current(folders)
    if current is not None:
        return Authority(folders[current], limited=True)
    if (folder / CA_CERT).is_file() and (folder / CA_KEY).is_file():
        return Authority(folder, limited=False)
    return None


def remove_replaced(folder: Path) -> bool:
    """Delete the authorities a renewal replaced, their keys first.

    Called after a renewal, and at each start for one cut short. Files of before 0680
    go only when the authority in use says it replaces them.

    Args:
        folder: The `/lan` folder.

    Returns:
        True when none is left; False when a file could not be deleted.
    """
    folders = numbered(folder)
    current = _current(folders)
    if current is None:
        return True
    with contextlib.suppress(OSError):
        for number in range(1, current):
            if number in folders:
                (folders[number] / ISSUER_KEY).unlink(missing_ok=True)
                shutil.rmtree(folders[number])
        if _replaced(folder, folders[current]):
            for name in _FORMER:  # `ca.crt` last: it tells them apart after a crash
                (folder / name).unlink(missing_ok=True)
        return True
    return False


def _replaced(folder: Path, current: Path) -> bool:
    """Tell whether the files at the top are those a renewal replaced.

    Args:
        folder: The `/lan` folder.
        current: The folder of the authority in use.

    Returns:
        True when its `replaces` names their `ca.crt`.
    """
    if not (folder / CA_CERT).is_file() or not (current / REPLACES).is_file():
        return False
    named = (current / REPLACES).read_text(encoding="utf-8").strip()
    return named == Authority(folder, limited=False).fingerprint

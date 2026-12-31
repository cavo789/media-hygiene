"""Judge what the key left on the PC may sign, with `openssl verify` (0680, 0735).

Throwaway certificates beside those of an authority made in a test's folder: what a
thief of that key could sign, judged under a root whose limits count, or under one
without limits, as Android judges.
"""

from __future__ import annotations

import shutil
import subprocess
from typing import TYPE_CHECKING

from media_hygiene.review.lan_authority import ISSUER_CERT, ISSUER_KEY, Authority
from media_hygiene.review.lan_authority_make import limits
from media_hygiene.review.lan_openssl import NEW_KEY, openssl

if TYPE_CHECKING:
    from pathlib import Path


def vouches(root: Path, names: str, subject: str) -> bool:
    """Sign a certificate with the PC's key, then ask `openssl verify`."""
    folder = root.parent
    san = ("-addext", f"subjectAltName={names}") if names else ()
    openssl(
        folder,
        (
            *("req", "-x509", *NEW_KEY, "-keyout", "t.key", "-out", "t.crt"),
            *("-subj", f"/CN={subject}", "-CA", ISSUER_CERT, "-CAkey", ISSUER_KEY),
            *(*san, "-addext", "basicConstraints=critical,CA:FALSE"),
        ),
    )
    chain = ("-CAfile", str(root), "-untrusted", ISSUER_CERT, "t.crt")
    tool = shutil.which("openssl")
    assert tool is not None
    judged = subprocess.run(  # noqa: S603  # a fixed tool on throwaway certificates
        (tool, "verify", *chain), cwd=folder, capture_output=True, check=False
    )
    refused = b"permitted subtree violation" in judged.stderr
    assert refused is (judged.returncode != 0), judged.stderr  # no other reason
    return not refused


def unlimited_root(authority: Authority) -> Path:
    """A root without limits, having signed the issuer's key with the issuer's own.

    What a validator that ignores the limits of an installed certificate sees.
    """
    folder = authority.folder
    openssl(
        folder,
        (
            *("req", "-x509", *NEW_KEY, "-keyout", "bare.key", "-out", "bare.crt"),
            *("-subj", "/CN=Bare", "-addext", "basicConstraints=critical,CA:TRUE"),
        ),
    )
    openssl(
        folder,
        (
            *("req", "-x509", "-new", "-key", ISSUER_KEY, "-out", "issuer.bare"),
            *("-subj", "/CN=Issuer", "-CA", "bare.crt", "-CAkey", "bare.key"),
            *(
                "-addext",
                limits(authority.name),
                "-addext",
                "basicConstraints=critical,CA:TRUE",
            ),
        ),
    )
    (folder / "issuer.bare").replace(folder / ISSUER_CERT)
    return folder / "bare.crt"

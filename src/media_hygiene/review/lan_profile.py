"""The authority as an Apple configuration profile, `.mobileconfig` (0735).

An iPhone offers to install a profile as such, under a readable name, where a bare
`.crt` is a file to recognise. It holds the public certificate of the authority in use
and nothing else: read from `ca.crt` alone, whose key is kept nowhere (0680). It is not
signed, so the iPhone says *Not signed*: nobody outside the home vouches for it.
"""

from __future__ import annotations

import plistlib
import ssl
import uuid
from typing import TYPE_CHECKING, Final

from media_hygiene.i18n import _
from media_hygiene.review.lan_authority_make import CA_NAME

if TYPE_CHECKING:
    from media_hygiene.review.lan_authority import Authority

_IDENTIFIER: Final = "media-hygiene.home-network"
_ROOT: Final = "com.apple.security.root"
_FILE_NAME: Final = "media-hygiene-ca.crt"


def profile(authority: Authority) -> bytes:
    """Draw the profile of an authority: the same bytes each time it is asked.

    Args:
        authority: The authority in use.

    Returns:
        The property list.
    """
    # Exactly one certificate: anything more in the file is refused, never passed on.
    der = ssl.PEM_cert_to_DER_cert(authority.ca_cert.read_text("ascii"))
    mark = authority.fingerprint
    identifier = f"{_IDENTIFIER}.{mark[:16]}"
    certificate = {
        "PayloadType": _ROOT,
        "PayloadVersion": 1,
        "PayloadIdentifier": f"{identifier}.ca",
        "PayloadUUID": _uuid(f"{mark}.ca"),
        "PayloadDisplayName": CA_NAME,
        "PayloadCertificateFileName": _FILE_NAME,
        "PayloadContent": der,
    }
    content = {
        "PayloadType": "Configuration",
        "PayloadVersion": 1,
        "PayloadIdentifier": identifier,
        "PayloadUUID": _uuid(mark),
        "PayloadDisplayName": CA_NAME,
        "PayloadDescription": _(
            "Lets this device trust the page Media Hygiene opens on your PC, at "
            "home. Nothing else is changed."
        ),
        "PayloadContent": [certificate],
    }
    return plistlib.dumps(content)


def _uuid(name: str) -> str:
    """A UUID that stays the same for an authority.

    Args:
        name: What it stands for.

    Returns:
        It, in capitals as Apple writes them.
    """
    return str(uuid.uuid5(uuid.NAMESPACE_URL, f"{_IDENTIFIER}:{name}")).upper()

"""The `openssl` commands behind the home network's certificates (0430, 0680).

`openssl` is already in the image. A key may be given on the standard input, so that
the root's key (`lan_authority`) stays in memory and is never written to a disk.
"""

from __future__ import annotations

import shutil
import subprocess  # openssl only, its arguments built by the callers
from typing import TYPE_CHECKING, Final

if TYPE_CHECKING:
    from pathlib import Path

STDIN: Final = "/dev/stdin"  # where a key given in memory is read from
_TIMEOUT: Final = 60
_CURVE: Final = ("-pkeyopt", "ec_paramgen_curve:prime256v1")
NEW_KEY: Final = ("-newkey", "ec", *_CURVE, "-noenc")


def openssl(folder: Path, arguments: tuple[str, ...], given: bytes = b"") -> bytes:
    """Run `openssl` in a folder.

    Args:
        folder: Where the files are read and written.
        arguments: The command and its options.
        given: The standard input: a key, for an option naming `STDIN`.

    Returns:
        What it printed.

    Raises:
        OSError: `openssl` is missing.
    """
    tool = shutil.which("openssl")
    if tool is None:
        missing = "openssl"
        raise FileNotFoundError(missing)
    return subprocess.run(  # noqa: S603  # a fixed tool, arguments built by the callers
        (tool, *arguments),
        cwd=folder,
        check=True,
        capture_output=True,
        timeout=_TIMEOUT,
        input=given,
    ).stdout


def key_in_memory(folder: Path) -> bytes:
    """Draw a private key without writing it anywhere.

    Args:
        folder: Any folder to run in.

    Returns:
        The key, PEM.
    """
    return openssl(folder, ("genpkey", "-algorithm", "EC", *_CURVE))

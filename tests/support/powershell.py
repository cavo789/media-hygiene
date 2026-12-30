"""Run the functions of a rendered `mh.ps1` in PowerShell, on the stubs of a test."""

from __future__ import annotations

import json
import shutil
import subprocess
from typing import Final

import pytest

needs_pwsh: Final = pytest.mark.skipif(
    shutil.which("pwsh") is None, reason="PowerShell is not installed"
)


def run_powershell(program: str) -> dict[str, object]:
    """Run a program whose last line writes one JSON object.

    Args:
        program: The functions under test, the stubs, the steps, then the result.

    Returns:
        The object; the test fails when anything was written on the error stream.
    """
    tool = shutil.which("pwsh")
    assert tool is not None
    read = "Invoke-Expression ([Console]::In.ReadToEnd())"
    done = subprocess.run(  # noqa: S603  # the script under test, on stubs only
        (tool, "-NoProfile", "-Command", read),
        input=program,
        capture_output=True,
        text=True,
        check=False,
        timeout=120,
    )
    assert not done.stderr, done.stderr
    found: dict[str, object] = json.loads(done.stdout)
    return found

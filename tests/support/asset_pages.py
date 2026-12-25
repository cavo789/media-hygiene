"""A page as the browser runs it: its files (`{% script %}`, `{% style %}`) put back in.

The tests of what a page holds read its text: `whole` writes each file named by the page
at its place, each value of `mhData` back in the code (0672). The result is the page as
if every script and style were inline.
"""

from __future__ import annotations

import re
from http import HTTPStatus
from typing import Final

from media_hygiene.review.page_files import page_file_response

_STYLE: Final = re.compile(
    r'<link rel="stylesheet" (?P<nonce>nonce="[^"]*") '
    r'href="(?P<path>/assets/app/[^"]+)">'
)
_SCRIPT: Final = re.compile(
    r'(?:<script nonce="[^"]*">\(window\.mhData = window\.mhData \|\| \{\}\)'
    r"\.(?P<name>\w+) = \[\n(?P<data>.*?)\n\];</script>\n)?"
    r'<script (?P<nonce>nonce="[^"]*") src="(?P<path>/assets/app/[^"]+)"></script>',
    re.DOTALL,
)
FILE_PATH: Final = re.compile(r'"(?P<path>/assets/app/[^"]+)"')


def file_text(path: str) -> str:
    """The script or style a page of this run names."""
    response = page_file_response(path)
    assert response is not None
    assert response.status is HTTPStatus.OK, path
    return response.body.decode()


def whole(page: str) -> str:
    """The page, its files inline."""

    def script(found: re.Match[str]) -> str:
        """The script of a file, its data in its code."""
        code = file_text(found["path"])
        for index, value in enumerate((found["data"] or "").split(",\n")):
            code = code.replace(f"mhData.{found['name']}[{index}]", value)
        return f"<script {found['nonce']}>{code}</script>"

    styled = _STYLE.sub(
        lambda found: f"<style {found['nonce']}>{file_text(found['path'])}</style>",
        page,
    )
    return _SCRIPT.sub(script, styled)


def page_text(page: bytes) -> str:
    """A page served, its files inline: what a test reads of it."""
    return whole(page.decode())

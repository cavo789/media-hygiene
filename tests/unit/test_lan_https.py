"""The home network's door in HTTPS: the PC's authority, its certificates (0430).

The authority made once and kept, the server certificate issued for the address and
issued again only when it changes or nears its end (0854; its limits
and its renewal: `test_lan_authority`),
the plain HTTP door (the steps, `ca.crt`, never a key, everything else on to HTTPS),
the access in HTTPS (origin, `Secure` cookie, the card's `ca` line), and `mh --lan`
mounting `/lan` for the home page only.
"""

from __future__ import annotations

import asyncio
import json
import re
from dataclasses import replace
from datetime import UTC, datetime, timedelta
from http import HTTPStatus
from pathlib import Path
from typing import Final

import pytest

from media_hygiene.paths.docker_run import Shell
from media_hygiene.paths.mounts import MountTable
from media_hygiene.review import lan_authority_make, lan_server_cert
from media_hygiene.review.doors import LAN_CA_DOOR_PORT, LAN_CA_PORT
from media_hygiene.review.http import Request
from media_hygiene.review.lan import LAN_SECRET_VARIABLE, LanAccess, lan_access
from media_hygiene.review.lan_address import LAN_ADDRESS_VARIABLE
from media_hygiene.review.lan_authority import (
    CA_CERT,
    ISSUER_CERT,
    ISSUER_KEY,
    SERVER_CERT,
    Authority,
    active_authority,
)
from media_hygiene.review.lan_ca_page import CA_DOWNLOAD, CaDoor
from media_hygiene.review.lan_card import CA_DOC, lan_response
from media_hygiene.review.lan_openssl import openssl
from media_hygiene.review.lan_pairing import Pairing
from media_hygiene.review.lan_renew import authority_shown
from media_hygiene.review.lan_server_cert import SERVER_DAYS, server_ends
from media_hygiene.review.lan_tls import (
    certificates,
    lan_folder,
    secure_door,
)
from media_hygiene.services.launcher import (
    LauncherCommands,
    launcher_script,
    render_script,
)
from tests.support.runtime import make_locations, make_runtime

_ADDRESS: Final = "192.168.1.20"
_OTHER: Final = "192.168.1.42"
_PORT: Final = 8088
_SECURE: Final = f"https://{_ADDRESS}:{_PORT}"
_LAN_DIR: Final = "MEDIA_HYGIENE_LAN_DIR"


def _get(door: CaDoor, path: str, method: str = "GET") -> tuple[HTTPStatus, bytes, str]:
    request = Request(method, path, {"host": f"{_ADDRESS}:{LAN_CA_PORT}"}, b"")
    answer = asyncio.run(door.handle(request))
    location = next((h for h in answer.headers if h.startswith("Location:")), "")
    return answer.status, answer.body, location


def test_the_authority_is_made_once_and_the_server_names_the_address(
    tmp_path: Path,
) -> None:
    """The authority is kept; only the server certificate follows the address."""
    assert certificates(tmp_path, _ADDRESS)
    made = active_authority(tmp_path)
    assert made is not None
    authority = made.ca_cert.read_bytes()
    server = made.folder / SERVER_CERT
    first = server.read_bytes()
    assert certificates(tmp_path, _ADDRESS)
    assert server.read_bytes() == first  # same address: kept
    assert certificates(tmp_path, _OTHER)
    assert active_authority(tmp_path) == made
    assert made.ca_cert.read_bytes() == authority  # phones keep trusting it
    assert server.read_bytes() != first


def _served(folder: Path, days: int, monkeypatch: pytest.MonkeyPatch) -> Authority:
    """An authority whose server certificate lasts this many days."""
    with monkeypatch.context() as patched:
        patched.setattr(lan_server_cert, "SERVER_DAYS", days)
        assert certificates(folder, _ADDRESS)
    authority = active_authority(folder)
    assert authority is not None
    return authority


def _left(authority: Authority) -> timedelta:
    ends = server_ends(authority.folder)
    assert ends is not None
    return ends - datetime.now(UTC)


def _verified(authority: Authority) -> bool:
    """Judge the page's certificate as a phone holding `ca.crt` does."""
    chain = ("-CAfile", CA_CERT, "-untrusted", ISSUER_CERT, SERVER_CERT)
    return b"OK" in openssl(authority.folder, ("verify", *chain))


@pytest.mark.parametrize("days", [1, 59, 62])
def test_a_certificate_near_its_end_is_issued_again(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, days: int
) -> None:
    """0854: the same address; the authority unchanged, the phones install nothing."""
    authority = _served(tmp_path, days, monkeypatch)
    again = days < 60
    installed = authority.ca_cert.read_bytes()
    server = authority.folder / SERVER_CERT
    first = server.read_bytes()
    assert certificates(tmp_path, _ADDRESS)
    assert (server.read_bytes() != first) is again
    assert (_left(authority) > timedelta(days=SERVER_DAYS - 1)) is again
    assert active_authority(tmp_path) == authority
    assert authority.ca_cert.read_bytes() == installed
    assert _verified(authority)


def test_a_certificate_that_cannot_be_read_is_issued_again(tmp_path: Path) -> None:
    """A file cut short keeps nobody out."""
    assert certificates(tmp_path, _ADDRESS)
    authority = active_authority(tmp_path)
    assert authority is not None
    (authority.folder / SERVER_CERT).write_bytes(b"cut")
    assert certificates(tmp_path, _ADDRESS)
    assert _verified(authority)


def test_the_page_s_certificate_never_outlives_the_authority(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Near the authority's end: no longer than it, and not issued at every start."""
    monkeypatch.setattr(lan_authority_make, "CA_DAYS", 30)
    assert certificates(tmp_path, _ADDRESS)
    authority = active_authority(tmp_path)
    assert authority is not None
    ends = server_ends(authority.folder)
    assert ends is not None
    assert ends <= authority.ends()
    server = (authority.folder / SERVER_CERT).read_bytes()
    assert certificates(tmp_path, _ADDRESS)  # a new one would last no longer
    assert (authority.folder / SERVER_CERT).read_bytes() == server


@pytest.mark.parametrize("days", [30, 90])
def test_the_card_warns_before_the_authority_ends(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, days: int
) -> None:
    """Each phone must then install a new one: said weeks before."""
    monkeypatch.setenv(_LAN_DIR, str(tmp_path))
    monkeypatch.setattr(lan_authority_make, "CA_DAYS", days)
    assert certificates(tmp_path, _ADDRESS)
    shown = authority_shown(LanAccess(_ADDRESS, _PORT, b"x" * 32, secure=True))
    held = shown["authority"]
    assert isinstance(held, dict)
    assert held["ending"] is (days < 60)


def test_a_folder_that_cannot_hold_them_keeps_plain_http(tmp_path: Path) -> None:
    """Without the folder, no certificate: the door stays plain HTTP."""
    assert not certificates(tmp_path / "missing", _ADDRESS)


def test_the_folder_is_taken_only_when_mounted(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """`/lan` is used only when it is a folder to write to."""
    monkeypatch.setenv(_LAN_DIR, str(tmp_path / "missing"))
    assert lan_folder() is None
    assert secure_door(_ADDRESS) is None
    monkeypatch.setenv(_LAN_DIR, str(tmp_path))
    assert lan_folder() == tmp_path
    assert secure_door(_ADDRESS) is not None


def test_the_plain_door_hands_out_the_authority_only(tmp_path: Path) -> None:
    """The steps and `ca.crt`; never a key; the rest goes on to HTTPS."""
    assert certificates(tmp_path, _ADDRESS)
    door = CaDoor(tmp_path, _SECURE)
    status, body, _location = _get(door, CA_DOWNLOAD)
    assert status is HTTPStatus.OK
    authority = active_authority(tmp_path)
    assert authority is not None
    assert body == authority.ca_cert.read_bytes()
    status, body, _location = _get(door, "/")
    assert status is HTTPStatus.OK
    assert CA_DOWNLOAD.encode() in body
    assert f"{_SECURE}/".encode() in body
    key = (authority.folder / ISSUER_KEY).read_bytes()
    for path in (f"/{ISSUER_KEY}", "/ca.key", "/pair/01234567", "/api/state"):
        status, body, location = _get(door, path)
        assert status is HTTPStatus.SEE_OTHER
        assert location == f"Location: {_SECURE}{path}"
        assert key not in body
    assert _get(door, "/", "POST")[0] is HTTPStatus.METHOD_NOT_ALLOWED


def test_the_access_is_https_with_the_certificates(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The access is HTTPS with `/lan` mounted, plain HTTP without it."""
    monkeypatch.setenv(LAN_ADDRESS_VARIABLE, _ADDRESS)
    monkeypatch.setenv(LAN_SECRET_VARIABLE, "s" * 64)
    monkeypatch.setenv(_LAN_DIR, str(tmp_path / "missing"))
    plain = lan_access(_PORT)
    assert plain is not None
    assert not plain.secure
    assert plain.origin == f"http://{_ADDRESS}:{_PORT}"
    monkeypatch.setenv(_LAN_DIR, str(tmp_path))
    secure = lan_access(_PORT)
    assert secure is not None
    assert secure.secure
    assert secure.origin == _SECURE
    assert secure.pair_url.startswith(f"{_SECURE}/pair/")


@pytest.mark.parametrize("secure", [True, False])
def test_the_cookie_and_the_card_follow_https(*, secure: bool) -> None:
    """The cookie is `Secure` and the card names the certificate under HTTPS."""
    lan = LanAccess(_ADDRESS, _PORT, b"x" * 32, secure=secure)
    answer = Pairing().check(lan, Request("GET", f"/pair/{lan.code}", {}))
    cookie = next(h for h in answer.headers if h.startswith("Set-Cookie:"))
    assert cookie.endswith("; Secure") is secure
    card = json.loads(lan_response(lan).body)
    assert card.get("ca") == (f"http://{_ADDRESS}:{LAN_CA_PORT}/" if secure else None)
    assert ("caHelp" in card) is secure


@pytest.mark.parametrize(
    ("language", "heading"),
    [
        ("en", "### Once per phone: install the certificate"),
        ("fr", "### Une fois par téléphone : installer le certificat"),
    ],
)
def test_the_card_links_the_steps_of_the_docs(language: str, heading: str) -> None:
    """The anchor of `CA_DOC` is the heading of each language (GitHub's slug)."""
    page = Path("documentation", language, "commands", "home.md").read_text("utf-8")
    assert heading in page
    title = heading.removeprefix("### ").lower()
    slug = "#" + re.sub(r"[^\w\- ]", "", title).replace(" ", "-")
    assert slug == (CA_DOC.en if language == "en" else CA_DOC.fr)


def test_mh_lan_mounts_the_certificates_for_home_and_the_slideshow(
    tmp_path: Path,
) -> None:
    """`mh --lan` mounts `/lan` for the home page and the slideshow alike (2026-10-28).

    The slideshow in plain HTTP sent a phone that installed the app to its offline
    page: the phone's remote is HTTPS too, the TV is served by the plain door.
    """
    runtime = replace(
        make_runtime(make_locations(tmp_path)), mounts=MountTable(frozenset())
    )
    commands = LauncherCommands(("audit", "home"), (), ("home",), (), _PORT)
    script = render_script(launcher_script(runtime, Shell.POWERSHELL, commands))
    mount = r'''-v', "$HOME\media-hygiene\lan:/lan"'''
    assert mount in script
    assert f":{LAN_CA_PORT}:{LAN_CA_DOOR_PORT}" in script
    mounting = [line for line in script.splitlines() if ":/lan" in line]
    assert not any("-eq 'home'" in line for line in mounting)
    page = script[script.index("_lan_page($command) {") :]
    shows = page[: page.index("\n}")]
    assert "@('home', 'slideshow')" in shows
    assert mount in shows

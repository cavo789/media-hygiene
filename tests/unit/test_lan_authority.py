"""The authority the phones install: home addresses only, renewed on demand (0680).

Throwaway keys in `tmp_path`. `openssl verify` judges certificates signed with the key
that stays on the PC, as a thief would: also with a root whose limits are not looked at,
as Android does. An authority of before keeps working until renewed; a crash at any
step of a renewal leaves one whole authority.
"""

from __future__ import annotations

import asyncio
import json
import shutil
import ssl
import subprocess
from datetime import UTC, datetime, timedelta
from http import HTTPStatus
from pathlib import Path
from typing import Final

import pytest

from media_hygiene.review import lan_tls
from media_hygiene.review.doors import Door
from media_hygiene.review.http import Request, Response
from media_hygiene.review.lan import COOKIE_NAME, LanAccess
from media_hygiene.review.lan_address import LAN_VPN_VARIABLE, is_home_address
from media_hygiene.review.lan_app import LanApp
from media_hygiene.review.lan_authority import (
    CA_CERT,
    CA_KEY,
    ISSUER_CERT,
    ISSUER_KEY,
    SERVER_CERT,
    SERVER_KEY,
    Authority,
    active_authority,
)
from media_hygiene.review.lan_authority_make import (
    CA_DAYS,
    DRAFT,
    LIMITS,
    draft_authority,
    put_in_use,
)
from media_hygiene.review.lan_ca_page import steps_page
from media_hygiene.review.lan_openssl import NEW_KEY, openssl
from media_hygiene.review.lan_paths import LAN_PATH
from media_hygiene.review.lan_renew import RENEW_PATH
from media_hygiene.review.lan_tls import certificates, renew_authority, server_context

_ADDRESS: Final = "192.168.1.20"
_PORT: Final = 8088
_LAN_DIR: Final = "MEDIA_HYGIENE_LAN_DIR"


def _made(folder: Path) -> Authority:
    """The authority in use."""
    authority = active_authority(folder)
    assert authority is not None
    return authority


def _former(folder: Path) -> Authority:
    """An authority as made before 0680: no limit, its key at the top."""
    openssl(
        folder,
        (
            *("req", "-x509", *NEW_KEY, "-keyout", CA_KEY, "-out", CA_CERT),
            *("-days", "7300", "-subj", "/CN=Media Hygiene (this PC)"),
            *("-addext", "basicConstraints=critical,CA:TRUE"),
            *("-addext", "keyUsage=critical,keyCertSign,cRLSign"),
        ),
    )
    assert certificates(folder, _ADDRESS)
    return _made(folder)


def _verified(root: Path, names: str, subject: str) -> bool:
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


def _unlimited_root(authority: Authority) -> Path:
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
            *("-addext", LIMITS, "-addext", "basicConstraints=critical,CA:TRUE"),
        ),
    )
    (folder / "issuer.bare").replace(folder / ISSUER_CERT)
    return folder / "bare.crt"


def test_the_authority_carries_the_limits_and_five_years(tmp_path: Path) -> None:
    """Read back with `openssl x509 -text`, on the root and on the issuer."""
    assert certificates(tmp_path, _ADDRESS)
    authority = _made(tmp_path)
    assert authority.limited
    for name in (CA_CERT, ISSUER_CERT):
        text = openssl(authority.folder, ("x509", "-in", name, "-noout", "-text"))
        said = text.decode()
        assert "X509v3 Name Constraints: critical" in said
        for network in (
            "IP:10.0.0.0/255.0.0.0",
            "IP:172.16.0.0/255.240.0.0",
            "IP:192.168.0.0/255.255.0.0",
            "IP:100.64.0.0/255.192.0.0",
            "DNS:media-hygiene.invalid",
        ):
            assert network in said
    left = authority.ends() - datetime.now(UTC)
    assert timedelta(days=CA_DAYS - 1) < left <= timedelta(days=CA_DAYS)


_JUDGED: Final = [
    ("IP:192.168.1.20", "x y", True),
    ("IP:10.0.0.7", "x y", True),
    ("IP:172.31.255.254", "x y", True),
    ("IP:100.64.0.1", "x y", True),  # Tailscale's first and last
    ("IP:100.127.255.254", "x y", True),
    ("IP:100.63.255.254", "x y", False),
    ("IP:100.128.0.1", "x y", False),
    ("IP:172.32.0.1", "x y", False),
    ("IP:93.184.216.34", "x y", False),
    ("IP:2606:2800:220:1::1", "x y", False),
    ("DNS:www.example.com", "x y", False),
    ("IP:192.168.1.20,DNS:www.example.com", "x y", False),
    ("", "www.example.com", False),  # the old way, in the subject alone
]


@pytest.mark.parametrize("bare", [False, True])
def test_a_stolen_key_vouches_for_home_and_tailscale_only(
    tmp_path: Path, *, bare: bool
) -> None:
    """A public name or address is refused, also when the root's limits are ignored."""
    assert certificates(tmp_path, _ADDRESS)
    authority = _made(tmp_path)
    root = _unlimited_root(authority) if bare else authority.ca_cert
    for names, subject, accepted in _JUDGED:
        found = _verified(root, names, subject)
        assert found is accepted, (names, subject)


def test_the_root_s_key_is_nowhere_and_the_others_are_the_owner_s(
    tmp_path: Path,
) -> None:
    """No key on the disk is the root's; each one is readable by its owner only."""
    assert certificates(tmp_path, _ADDRESS)
    folder = _made(tmp_path).folder
    keys = sorted(tmp_path.rglob("*.key"))
    assert [key.name for key in keys] == [ISSUER_KEY, SERVER_KEY]
    root = openssl(folder, ("x509", "-in", CA_CERT, "-noout", "-pubkey"))
    for key in keys:
        assert key.stat().st_mode & 0o077 == 0
        assert openssl(folder, ("pkey", "-in", key.name, "-pubout")) != root
    assert not [p for p in tmp_path.iterdir() if p != folder]


@pytest.mark.parametrize("address", ["198.18.0.1", "100.64.0.1"])
def test_an_address_not_of_a_home_stays_plain_http(
    tmp_path: Path, address: str
) -> None:
    """Private for Python, or Tailscale's without `--vpn` (0685)."""
    assert not is_home_address(address)
    assert not certificates(tmp_path, address)
    assert active_authority(tmp_path) is None


def test_a_vpn_address_needs_no_new_authority(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """`mh --lan --vpn`: the page's certificate only; a public address never."""
    assert certificates(tmp_path, _ADDRESS)
    authority = _made(tmp_path)
    installed = authority.ca_cert.read_bytes()
    monkeypatch.setenv(LAN_VPN_VARIABLE, "1")
    assert certificates(tmp_path, "100.101.102.103")
    assert _made(tmp_path) == authority
    assert authority.ca_cert.read_bytes() == installed
    chain = ("-CAfile", CA_CERT, "-untrusted", ISSUER_CERT, SERVER_CERT)
    assert openssl(authority.folder, ("verify", *chain))
    assert not certificates(tmp_path, "8.8.8.8")


async def _hello(server: asyncio.Server, root: Path) -> bytes:
    """What a client trusting this root alone reads."""
    host, port = server.sockets[0].getsockname()[:2]
    client = ssl.create_default_context(cafile=root)
    reader, writer = await asyncio.open_connection(
        host, port, ssl=client, server_hostname=_ADDRESS
    )
    said = await reader.read()
    writer.close()
    return said


def test_a_phone_opens_the_page_before_and_after_a_renewal(tmp_path: Path) -> None:
    """A former authority works; renewed while the door is open, the new one does."""
    folder, phone = tmp_path / "lan", tmp_path / "phone"
    folder.mkdir()
    phone.mkdir()
    old = Path(shutil.copy(_former(folder).ca_cert, phone / "old.crt"))

    async def answer(_: asyncio.StreamReader, writer: asyncio.StreamWriter) -> None:
        writer.write(b"ok")
        await writer.drain()
        writer.close()

    async def visits() -> None:
        door = await asyncio.start_server(
            answer, "127.0.0.1", 0, ssl=server_context(folder)
        )
        async with door:
            assert await _hello(door, old) == b"ok"
            assert renew_authority(folder, _ADDRESS)
            assert await _hello(door, _made(folder).ca_cert) == b"ok"
            with pytest.raises(ssl.SSLCertVerificationError):
                await _hello(door, old)

    asyncio.run(visits())


def test_a_former_authority_is_never_renewed_by_itself(tmp_path: Path) -> None:
    """A start, another address: the same authority; the user's renewal ends it."""
    before = _former(tmp_path)
    held = before.ca_cert.read_bytes()
    assert not before.limited
    assert certificates(tmp_path, "192.168.1.42")
    assert _made(tmp_path) == before
    assert before.ca_cert.read_bytes() == held
    (tmp_path / "phones.json").write_text("{}", encoding="utf-8")
    assert renew_authority(tmp_path, _ADDRESS)
    assert _made(tmp_path).limited
    left = {path.name for path in tmp_path.iterdir()}
    assert left == {"authority-1", "phones.json"}  # `ca.key` gone, the phones kept
    assert renew_authority(tmp_path, _ADDRESS)
    assert {p.name for p in tmp_path.iterdir()} == {"authority-2", "phones.json"}


def test_a_renewal_that_fails_keeps_the_former_authority(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """`openssl` failing half-way: nothing changed for the phones."""
    before = _former(tmp_path)
    held = before.ca_cert.read_bytes()

    def fails(*_: object) -> None:
        raise subprocess.CalledProcessError(1, "openssl")

    with monkeypatch.context() as patched:
        patched.setattr(lan_tls, "issue_server", fails)
        assert not renew_authority(tmp_path, _ADDRESS)
    assert (tmp_path / DRAFT).is_dir()  # what a crash there leaves
    assert _made(tmp_path) == before
    assert before.ca_cert.read_bytes() == held
    assert certificates(tmp_path, _ADDRESS)
    assert _made(tmp_path) == before
    assert renew_authority(tmp_path, _ADDRESS)  # the draft left is no obstacle
    assert not (tmp_path / DRAFT).exists()


def test_a_crash_after_the_rename_ends_at_the_next_start(tmp_path: Path) -> None:
    """The new authority is in use; the former key goes at the next start."""
    _former(tmp_path)
    put_in_use(tmp_path, draft_authority(tmp_path))
    assert (tmp_path / CA_KEY).is_file()
    assert _made(tmp_path).limited
    assert certificates(tmp_path, _ADDRESS)
    assert not (tmp_path / CA_KEY).exists()
    assert not (tmp_path / CA_CERT).exists()


def test_former_files_no_renewal_replaced_are_left(tmp_path: Path) -> None:
    """An older version of the tool run since made its own: not ours to delete."""
    assert certificates(tmp_path, _ADDRESS)
    (tmp_path / CA_CERT).write_text("another", encoding="utf-8")
    (tmp_path / CA_KEY).write_text("another", encoding="utf-8")
    assert certificates(tmp_path, _ADDRESS)
    assert (tmp_path / CA_KEY).is_file()


def test_an_authority_missing_a_file_is_made_again(tmp_path: Path) -> None:
    """Its key deleted by hand: a new one, beside it, never a page without HTTPS."""
    assert certificates(tmp_path, _ADDRESS)
    (_made(tmp_path).folder / ISSUER_KEY).unlink()
    assert certificates(tmp_path, _ADDRESS)
    assert _made(tmp_path).folder.name == "authority-2"
    assert (_made(tmp_path).folder / SERVER_CERT).is_file()


class _Home:
    """The home page behind the door."""

    async def handle(self, _: Request) -> Response:
        """Answer anything."""
        return Response(HTTPStatus.OK, b"home")


def _app(folder: Path, monkeypatch: pytest.MonkeyPatch) -> LanApp:
    """The home network's door over a `/lan` folder, in HTTPS."""
    monkeypatch.setenv(_LAN_DIR, str(folder))
    lan = LanAccess(_ADDRESS, _PORT, b"x" * 32, secure=True)
    return LanApp(_Home(), lan, lambda: b"phone")


def _pc(app: LanApp, path: str, body: object = None) -> tuple[HTTPStatus, dict]:  # type: ignore[type-arg]
    """Ask from the PC's own page."""
    headers = {"host": f"127.0.0.1:{_PORT}", "content-type": "application/json"}
    method = "GET" if body is None else "POST"
    request = Request(method, path, headers, json.dumps(body).encode())
    answer = asyncio.run(app.handle(request))
    return answer.status, json.loads(answer.body)


def test_the_pc_s_card_renews_the_authority_it_shows(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The card says it is not limited; renewed once, even clicked twice."""
    _former(tmp_path)
    app = _app(tmp_path, monkeypatch)
    _status, card = _pc(app, LAN_PATH)
    shown = card["authority"]
    assert card["renew"] == RENEW_PATH
    assert shown["limited"] is False
    assert shown["leftover"] is False
    asked = {"id": shown["id"]}
    status, after = _pc(app, RENEW_PATH, asked)
    assert status is HTTPStatus.OK
    assert after["authority"]["limited"] is True
    assert after["authority"]["ends"] == _made(tmp_path).ends().date().isoformat()
    status, again = _pc(app, RENEW_PATH, asked)  # an old tab, a second click
    assert status is HTTPStatus.CONFLICT
    assert again == after
    assert _pc(app, RENEW_PATH, [])[0] is HTTPStatus.BAD_REQUEST


def test_a_refused_renewal_says_what_is_still_there(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """500, with the former authority as the disk holds it."""
    _former(tmp_path)
    app = _app(tmp_path, monkeypatch)
    shown = _pc(app, LAN_PATH)[1]["authority"]
    monkeypatch.setattr(shutil, "which", lambda _: None)
    status, answer = _pc(app, RENEW_PATH, {"id": shown["id"]})
    assert status is HTTPStatus.INTERNAL_SERVER_ERROR
    assert answer["authority"] == shown


def test_a_phone_never_renews(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Paired or not, from the home network: 403, the authority kept."""
    before = _former(tmp_path)
    app = _app(tmp_path, monkeypatch)
    body = json.dumps({"id": before.fingerprint}).encode()
    host = {"host": f"{_ADDRESS}:{_PORT}", "content-type": "application/json"}
    for cookie in ({}, {"cookie": f"{COOKIE_NAME}={app.lan.token}"}):
        request = Request("POST", RENEW_PATH, host | cookie, body, Door.LAN)
        assert asyncio.run(app.handle(request)).status is HTTPStatus.FORBIDDEN
    assert _made(tmp_path) == before


def test_the_phone_s_page_says_what_installing_means(tmp_path: Path) -> None:
    """Home addresses only and the end; not said of an authority of before."""
    limited, former = tmp_path / "limited", tmp_path / "former"
    limited.mkdir()
    former.mkdir()
    assert certificates(limited, _ADDRESS)
    said = steps_page(limited, "https://x").body.decode()
    assert "never a website" in said
    assert _made(limited).ends().date().isoformat() in said
    _former(former)
    warned = steps_page(former, "https://x").body.decode()
    assert "never a website" not in warned
    assert "not limited to your home" in warned
    assert RENEW_PATH not in warned

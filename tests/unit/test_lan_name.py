"""The page by the PC's name, and the authority as an iPhone's profile (0735).

`<pc>.local` beside the address: the authority vouches for that single name, only when
made knowing it, and `openssl verify` refuses every other name signed with the key left
on the PC, also under a root whose limits are not looked at. The `.mobileconfig` holds
the public certificate of the authority in use, never a key.
"""

from __future__ import annotations

import asyncio
import plistlib
import ssl
from http import HTTPStatus
from typing import TYPE_CHECKING, Final

import pytest

from media_hygiene.review.doors import LAN_CA_PORT, Door
from media_hygiene.review.http import ContentType, Request, Response
from media_hygiene.review.lan import COOKIE_NAME, LanAccess, lan_access
from media_hygiene.review.lan_address import LAN_ADDRESS_VARIABLE, LAN_VPN_VARIABLE
from media_hygiene.review.lan_app import LanApp
from media_hygiene.review.lan_authority import SERVER_CERT, Authority, active_authority
from media_hygiene.review.lan_ca_page import CA_DOWNLOAD, PROFILE_DOWNLOAD, CaDoor
from media_hygiene.review.lan_name import LAN_NAME_VARIABLE, pc_name
from media_hygiene.review.lan_openssl import openssl
from media_hygiene.review.lan_paths import LAN_PATH
from media_hygiene.review.lan_renew import authority_shown
from media_hygiene.review.lan_tls import certificates, renew_authority
from media_hygiene.slideshow.door import Door as ScreenDoor
from media_hygiene.slideshow.door import Visitor
from media_hygiene.slideshow.screens import Screens
from tests.support.lan_certificates import unlimited_root, vouches

if TYPE_CHECKING:
    from pathlib import Path

_ADDRESS: Final = "192.168.1.20"
_PORT: Final = 8088
_NAME: Final = "desk.local"
_NAMED: Final = f"https://{_NAME}:{_PORT}"


@pytest.fixture
def lan_dir(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """The `/lan` folder of a PC named DESK, opened to its home network."""
    monkeypatch.setenv("MEDIA_HYGIENE_LAN_DIR", str(tmp_path))
    monkeypatch.setenv(LAN_ADDRESS_VARIABLE, _ADDRESS)
    monkeypatch.setenv(LAN_NAME_VARIABLE, "DESK")
    return tmp_path


def _made(folder: Path) -> Authority:
    """The authority in use, made when there is none."""
    assert certificates(folder, _ADDRESS)
    authority = active_authority(folder)
    assert authority is not None
    return authority


def _names(authority: Authority) -> str:
    """The names of the page's certificate, as openssl reads them."""
    shown = ("-noout", "-ext", "subjectAltName")
    return openssl(authority.folder, ("x509", "-in", SERVER_CERT, *shown)).decode()


def _access() -> LanAccess:
    """The access of this run."""
    lan = lan_access(_PORT)
    assert lan is not None
    return lan


@pytest.mark.parametrize(
    ("given", "name"),
    [
        ("DESK", "desk.local"),
        ("my-pc-2", "my-pc-2.local"),
        ("", ""),
        ("a.b", ""),
        ("-pc", ""),
        ("pc_1", ""),
        ("pc,DNS:www.example.com", ""),
        ("x" * 64, ""),
    ],
)
def test_only_a_plain_computer_name_is_taken(
    monkeypatch: pytest.MonkeyPatch, given: str, name: str
) -> None:
    """One label: nothing that would add a name to the certificate."""
    monkeypatch.setenv(LAN_NAME_VARIABLE, given)
    assert pc_name() == name


@pytest.mark.parametrize("bare", [False, True])
def test_a_stolen_key_vouches_for_the_pc_s_name_and_no_other(
    lan_dir: Path, *, bare: bool
) -> None:
    """A website, another PC, `.local` as a whole: refused, limits ignored or not."""
    authority = _made(lan_dir)
    root = unlimited_root(authority) if bare else authority.ca_cert
    for names, accepted in (
        (f"DNS:{_NAME}", True),
        (f"IP:{_ADDRESS},DNS:{_NAME}", True),
        ("DNS:other.local", False),
        ("DNS:mydesk.local", False),
        ("DNS:*.local", False),
        ("DNS:www.example.com", False),
        (f"DNS:{_NAME}.example.com", False),
        (f"DNS:{_NAME},DNS:www.example.com", False),
        ("IP:93.184.216.34", False),
    ):
        assert vouches(root, names, "x y") is accepted, names


def test_the_page_s_certificate_holds_the_address_and_the_name(lan_dir: Path) -> None:
    """A phone trusting the authority accepts both; kept at the next start."""
    authority = _made(lan_dir)
    said = _names(authority)
    assert f"IP Address:{_ADDRESS}" in said
    assert f"DNS:{_NAME}" in said
    held = (authority.folder / SERVER_CERT).read_bytes()
    assert (_made(lan_dir).folder / SERVER_CERT).read_bytes() == held


def test_a_phone_checks_the_name_over_tls(lan_dir: Path) -> None:
    """The handshake a phone makes, trusting `ca.crt` alone."""
    authority = _made(lan_dir)
    server = ssl.create_default_context(ssl.Purpose.CLIENT_AUTH)
    folder = authority.folder
    server.load_cert_chain(folder / SERVER_CERT, folder / "server.key")
    client = ssl.create_default_context(cafile=authority.ca_cert)

    async def visit(name: str) -> None:
        door = await asyncio.start_server(
            lambda _, writer: writer.close(), "127.0.0.1", 0, ssl=server
        )
        async with door:
            port = door.sockets[0].getsockname()[1]
            _, writer = await asyncio.open_connection(
                "127.0.0.1", port, ssl=client, server_hostname=name
            )
            writer.close()

    for name in (_NAME, _ADDRESS):
        asyncio.run(visit(name))
    with pytest.raises(ssl.SSLCertVerificationError):
        asyncio.run(visit("other.local"))


def test_an_authority_made_before_is_named_by_a_renewal_only(
    lan_dir: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Never silently: the phones would refuse the page. The card offers it."""
    with monkeypatch.context() as unnamed:
        unnamed.delenv(LAN_NAME_VARIABLE)
        before = _made(lan_dir)
    installed = before.ca_cert.read_bytes()
    after = _made(lan_dir)
    assert after == before
    assert after.ca_cert.read_bytes() == installed
    assert "DNS:" not in _names(after)
    shown = authority_shown(_access())["authority"]
    assert isinstance(shown, dict)
    assert shown["namable"] == _NAME
    assert "named" not in shown
    assert renew_authority(lan_dir, _ADDRESS)
    assert f"DNS:{_NAME}" in _names(_made(lan_dir))
    shown = authority_shown(_access())["authority"]
    assert isinstance(shown, dict)
    assert shown["named"] == f"{_NAMED}/"
    assert "namable" not in shown


def test_a_pc_renamed_keeps_its_phones(
    lan_dir: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The page stays open at the address; its certificate drops the former name."""
    before = _made(lan_dir)
    monkeypatch.setenv(LAN_NAME_VARIABLE, "LAPTOP")
    after = _made(lan_dir)
    assert after == before
    assert "DNS:" not in _names(after)
    assert f"IP Address:{_ADDRESS}" in _names(after)


def test_no_name_over_a_vpn_nor_without_https(
    lan_dir: Path,
    monkeypatch: pytest.MonkeyPatch,
    tmp_path_factory: pytest.TempPathFactory,
) -> None:
    """Multicast DNS does not pass a VPN; in clear, a name could be anybody's."""
    assert _access().name == _NAME
    monkeypatch.setenv(LAN_VPN_VARIABLE, "1")
    assert _access().name == ""
    shown = authority_shown(_access())["authority"]
    assert isinstance(shown, dict)
    assert not {"named", "namable"} & shown.keys()
    monkeypatch.delenv(LAN_VPN_VARIABLE)
    missing = tmp_path_factory.mktemp("none") / "missing"
    monkeypatch.setenv("MEDIA_HYGIENE_LAN_DIR", str(missing))
    assert not _access().secure
    assert _access().name == ""
    assert lan_dir.is_dir()


class _Home:
    """The home page behind the door."""

    async def handle(self, request: Request) -> Response:
        """Answer with the host it was asked under."""
        return Response(HTTPStatus.OK, request.headers["host"].encode())


_HOSTS: Final = [
    (f"{_ADDRESS}:{_PORT}", True),
    (f"{_NAME}:{_PORT}", True),
    (_NAME, False),
    (f"{_NAME}:{LAN_CA_PORT}", False),
    (f"{_NAME}.:{_PORT}", False),
    (f"other.local:{_PORT}", False),
    (f"www.example.com:{_PORT}", False),
    ("", False),
]


@pytest.mark.parametrize(("host", "taken"), _HOSTS)
def test_the_doors_answer_to_the_address_and_the_name_only(
    host: str, *, taken: bool
) -> None:
    """The home page's and the slideshow's; no name, nothing but the address."""
    lan = LanAccess(_ADDRESS, _PORT, b"x" * 32, secure=True, name=_NAME)
    request = Request("GET", "/", {"host": host}, b"", Door.LAN)
    answer = asyncio.run(LanApp(_Home(), lan, lambda: b"phone").handle(request))
    refused = answer.status is HTTPStatus.FORBIDDEN
    assert refused is not taken
    outside = ScreenDoor(lan, Screens()).visitor(request) is Visitor.OUTSIDER
    assert outside is not taken
    unnamed = LanAccess(_ADDRESS, _PORT, b"x" * 32, secure=True)
    assert unnamed.names_me(request) is (host == f"{_ADDRESS}:{_PORT}")


@pytest.mark.parametrize(
    ("origin", "passes"),
    [
        (_NAMED, True),
        (f"https://{_ADDRESS}:{_PORT}", True),
        (f"http://{_NAME}:{_PORT}", False),
        (f"https://other.local:{_PORT}", False),
    ],
)
def test_a_post_from_another_site_is_refused(origin: str, *, passes: bool) -> None:
    """The page's own origin, by its address or its name; the PC's card never."""
    lan = LanAccess(_ADDRESS, _PORT, b"x" * 32, secure=True, name=_NAME)
    app = LanApp(_Home(), lan, lambda: b"phone")
    headers = {"host": f"{_NAME}:{_PORT}", "cookie": f"{COOKIE_NAME}={lan.token}"}
    page = Request("GET", "/", headers | {"origin": origin}, b"", Door.LAN)
    answer = asyncio.run(app.handle(page))
    assert (answer.status is HTTPStatus.OK) is passes
    card = Request("GET", LAN_PATH, headers, b"", Door.LAN)
    assert asyncio.run(app.handle(card)).status is HTTPStatus.FORBIDDEN
    local = ScreenDoor(lan, Screens()).local(page)
    assert (local.headers["origin"] != origin) is passes


def _plain(door: CaDoor, path: str, host: str) -> Response:
    """Ask the plain door."""
    request = Request("GET", path, {"host": f"{host}:{LAN_CA_PORT}"}, b"")
    return asyncio.run(door.handle(request))


def test_the_steps_lead_on_under_the_name_the_phone_came_by(lan_dir: Path) -> None:
    """Another name leads to the address; never to a name it was sent."""
    _made(lan_dir)
    address = f"https://{_ADDRESS}:{_PORT}"
    door = CaDoor(lan_dir, address)
    for host, origin in ((_NAME, _NAMED), (_ADDRESS, address), ("evil.local", address)):
        assert f'href="{origin}/"' in _plain(door, "/", host).body.decode()
        assert f"Location: {origin}/library" in _plain(door, "/library", host).headers


def test_the_profile_holds_the_public_certificate_only(lan_dir: Path) -> None:
    """The authority in use, whole, and no key: neither its text nor its bytes."""
    _made(lan_dir)
    door = CaDoor(lan_dir, f"https://{_ADDRESS}:{_PORT}")
    answer = _plain(door, PROFILE_DOWNLOAD, _ADDRESS)
    assert answer.content_type is ContentType.CA_PROFILE
    content = plistlib.loads(answer.body)
    assert content["PayloadType"] == "Configuration"
    (payload,) = content["PayloadContent"]
    assert payload["PayloadType"] == "com.apple.security.root"
    installed = _plain(door, CA_DOWNLOAD, _ADDRESS).body.decode()
    assert payload["PayloadContent"] == ssl.PEM_cert_to_DER_cert(installed)
    assert b"PRIVATE" not in answer.body
    for key in lan_dir.rglob("*.key"):
        secret = ssl.PEM_cert_to_DER_cert(
            key.read_text().replace("PRIVATE KEY", "CERTIFICATE")
        )
        assert secret not in payload["PayloadContent"]
        assert key.read_text().split("\n")[1].encode() not in answer.body


def test_the_profile_stays_the_same_until_a_renewal(lan_dir: Path) -> None:
    """Asked twice, one profile on the iPhone; a new authority, another one."""
    _made(lan_dir)
    door = CaDoor(lan_dir, f"https://{_ADDRESS}:{_PORT}")
    first = _plain(door, PROFILE_DOWNLOAD, _ADDRESS).body
    assert _plain(door, PROFILE_DOWNLOAD, _ADDRESS).body == first
    assert renew_authority(lan_dir, _ADDRESS)
    second = _plain(door, PROFILE_DOWNLOAD, _ADDRESS).body
    ids = [plistlib.loads(body)["PayloadUUID"] for body in (first, second)]
    assert ids[0] != ids[1]


def test_a_certificate_file_holding_a_key_is_never_served(lan_dir: Path) -> None:
    """A `ca.crt` tampered with: refused as a whole."""
    authority = _made(lan_dir)
    key = (authority.folder / "issuer.key").read_text()
    with authority.ca_cert.open("a") as file:
        file.write(key)
    door = CaDoor(lan_dir, f"https://{_ADDRESS}:{_PORT}")
    with pytest.raises(ValueError, match="PEM"):
        _plain(door, PROFILE_DOWNLOAD, _ADDRESS)


def test_no_authority_no_profile(lan_dir: Path) -> None:
    """404, as for the certificate."""
    door = CaDoor(lan_dir, f"https://{_ADDRESS}:{_PORT}")
    for path in (PROFILE_DOWNLOAD, CA_DOWNLOAD):
        assert _plain(door, path, _ADDRESS).status is HTTPStatus.NOT_FOUND

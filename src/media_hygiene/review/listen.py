"""The sockets a page's server listens on: the PC's door, and the home network's (0384).

The PC's door listens on the page's port, the home network's on `LAN_DOOR_PORT` only
when `mh --lan` asked for it: every request of the second one is marked `Door.LAN`,
so that no header can make it pass for the PC. With the certificates of `/lan` (0430)
that door is HTTPS, and a plain HTTP one beside it hands out the authority to install,
and serves the TV's pages under the slideshow (a TV cannot install it). The home
network's doors cap their connections and give less time to a request's head (0682).
Every door keeps a connection for the browser's next requests (0676); those waiting are
closed before the servers, which would wait for them.
"""

from __future__ import annotations

import asyncio
import contextlib
from dataclasses import dataclass, replace
from typing import TYPE_CHECKING, Final

from media_hygiene.review.connection import Served, serve_within
from media_hygiene.review.doors import LAN_CA_DOOR_PORT, Door, lan_door_port
from media_hygiene.review.kept import KeptConnections
from media_hygiene.review.lan_address import lan_address
from media_hygiene.review.lan_ca_page import CaDoor
from media_hygiene.review.lan_gate import (
    HANDSHAKE_SECONDS,
    HEAD_SECONDS,
    gated,
    lan_gate,
)
from media_hygiene.review.lan_tls import lan_folder, secure_door

if TYPE_CHECKING:
    from collections.abc import AsyncIterator, Awaitable, Callable

    from media_hygiene.review.http import Request, Response

    type Handle = Callable[[Request], Awaitable[Response]]

# Every interface of the container: Docker forwards the published ports to it.
LISTEN_HOST: Final = "0.0.0.0"  # noqa: S104


def lan_handle(handle: Handle) -> Handle:
    """Mark every request as come in by the home network's door, then answer it.

    Args:
        handle: Answers a request.

    Returns:
        The same, for the home network's socket.
    """

    async def marked(request: Request) -> Response:
        """Answer the request as come in by the home network's door.

        Args:
            request: The request.

        Returns:
            The response.
        """
        return await handle(replace(request, door=Door.LAN))

    return marked


@contextlib.asynccontextmanager
async def listening(
    handle: Handle, port: int, plain: Handle | None = None
) -> AsyncIterator[asyncio.Server]:
    """Listen on the PC's door, and on the home network's under `mh --lan`.

    Args:
        handle: Answers a request.
        port: The page's port (0: any free one).
        plain: Answers the plain HTTP door beside the HTTPS one, but the authority.

    Yields:
        The PC's server (its port is the page's).
    """
    kept = KeptConnections()
    served = Served(handle, kept=kept)
    async with contextlib.AsyncExitStack() as stack:
        server = await asyncio.start_server(
            lambda reader, writer: serve_within(reader, writer, served),
            LISTEN_HOST,
            port,
        )
        await stack.enter_async_context(server)
        lan_port = lan_door_port()
        if lan_port is not None:
            await _lan_doors(stack, _LanDoors(handle, plain, port, lan_port))
        stack.callback(kept.end)  # the last in, the first run on the way out
        yield server


@dataclass(frozen=True, slots=True)
class _LanDoors:
    """What the home network's doors answer, and their ports."""

    handle: Handle
    plain: Handle | None  # the plain HTTP door's pages, but the authority
    page_port: int  # as published on the PC's address
    port: int  # in the container


async def _lan_doors(stack: contextlib.AsyncExitStack, doors: _LanDoors) -> None:
    """Listen on the home network's door, and on the plain one beside it under HTTPS.

    Args:
        stack: Closes the servers, their waiting connections first.
        doors: What they answer.
    """
    kept = KeptConnections(lan_gate())
    address = lan_address()
    secure = None if address is None else secure_door(address)
    lan = await asyncio.start_server(
        lan_connection(lan_handle(doors.handle), kept),
        LISTEN_HOST,
        doors.port,
        ssl=secure,
        ssl_handshake_timeout=None if secure is None else HANDSHAKE_SECONDS,
    )
    await stack.enter_async_context(lan)
    folder = lan_folder()
    if secure is not None and folder is not None:
        origin = f"https://{address}:{doors.page_port}"
        screen = None if doors.plain is None else lan_handle(doors.plain)
        door = CaDoor(folder, origin, screen)
        await stack.enter_async_context(await _ca_door(door, kept))
    stack.callback(kept.end)


async def _ca_door(door: CaDoor, kept: KeptConnections) -> asyncio.Server:
    """Listen on the plain HTTP door that hands out the authority (0430).

    Args:
        door: Its pages.
        kept: The home network's connections kept open.

    Returns:
        The server, on `LAN_CA_DOOR_PORT`.
    """
    return await asyncio.start_server(
        lan_connection(door.handle, kept), LISTEN_HOST, LAN_CA_DOOR_PORT
    )


def lan_connection(
    handle: Handle, kept: KeptConnections
) -> Callable[[asyncio.StreamReader, asyncio.StreamWriter], Awaitable[None]]:
    """A home network door's connection handler: gated, its head given less time.

    Args:
        handle: Answers a request.
        kept: The home network's connections kept open.

    Returns:
        The handler for `asyncio.start_server`.
    """
    served = Served(handle, HEAD_SECONDS, kept)
    return gated(
        lan_gate(), lambda reader, writer: serve_within(reader, writer, served)
    )

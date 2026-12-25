"""The connections waiting for a request: a time limit, room made, an end.

A browser keeps its connections open between two pages (0676). Such a connection waits
`KEEP_SECONDS` at most, and never in the way of another device: once the home network's
doors are half full (`DoorGate.crowded`), answers close their connection as they did
before, and each device coming in closes the connection waiting for the longest time.
The caps (0682) are thus left whole to the connections at work. When the server ends,
every waiting connection is closed: only the answers being sent are waited for.
"""

from __future__ import annotations

import asyncio
from typing import TYPE_CHECKING, Final

from media_hygiene.review.serving import peer_of

if TYPE_CHECKING:
    from media_hygiene.review.lan_gate import DoorGate

# A phone asleep never answers the end of a TLS connection (asyncio waits 30 s for it).
_CLOSE_SECONDS: Final = 1.0


class KeptConnections:
    """The connections of a door that wait for a request, the oldest first."""

    __slots__ = ("_ended", "_gate", "_waiting")

    def __init__(self, gate: DoorGate | None = None) -> None:
        """Start without any connection.

        Args:
            gate: The caps of the home network's doors; None on the PC's.
        """
        self._gate = gate
        self._waiting: dict[asyncio.StreamWriter, str] = {}
        self._ended = False

    def may_keep(self, address: str) -> bool:
        """Tell whether a connection may wait for another request.

        Args:
            address: The device's address.

        Returns:
            False once the server ends, or while the doors are crowded.
        """
        crowded = self._gate is not None and self._gate.crowded(address)
        return not self._ended and not crowded

    async def first_byte(
        self, reader: asyncio.StreamReader, writer: asyncio.StreamWriter, seconds: float
    ) -> bytes:
        """Wait for the first byte of a request.

        Args:
            reader: What the browser sends.
            writer: The connection, closed meanwhile when its room is needed.
            seconds: The longest wait.

        Returns:
            The byte; empty when the connection is over.
        """
        if self._ended:
            return b""
        self._waiting[writer] = peer_of(writer)
        try:
            async with asyncio.timeout(seconds):
                first = await reader.read(1)
        except TimeoutError:
            _close(writer)
            return b""
        finally:
            self._waiting.pop(writer, None)
        # Closed while the request arrived: not run, as it could not be answered.
        return b"" if first and writer.is_closing() else first

    def make_room(self, address: str) -> None:
        """When the doors are crowded, close the connection waiting for the longest.

        Args:
            address: The device coming in, already counted by the gate.
        """
        if self._gate is None or not self._gate.crowded(address):
            return
        own = self._gate.crowded_by(address)  # another device's would not help
        for writer, waiting in self._waiting.items():
            if waiting == address or not own:
                del self._waiting[writer]
                _close(writer)
                return

    def end(self) -> None:
        """Close every waiting connection, and keep none any more: the server ends."""
        self._ended = True
        for writer in self._waiting:
            _close(writer)
        self._waiting.clear()


def _close(writer: asyncio.StreamWriter) -> None:
    """Close a waiting connection, whether or not the device takes part.

    Args:
        writer: The connection.
    """
    writer.close()
    loop = asyncio.get_running_loop()
    loop.call_later(_CLOSE_SECONDS, writer.transport.abort)

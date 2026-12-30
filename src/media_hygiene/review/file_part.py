"""Send a part of a file, a chunk at a time: a video, a zip (`respond`)."""

from __future__ import annotations

import asyncio
import contextlib
from functools import partial
from typing import TYPE_CHECKING, Final

from media_hygiene.review.reach import in_time

if TYPE_CHECKING:
    from typing import BinaryIO

    from media_hygiene.review.http import FilePart

CHUNK: Final = 256 * 1024


async def send_part(writer: asyncio.StreamWriter, part: FilePart) -> bool:
    """Read the part a chunk at a time, in a thread, and send each chunk.

    A file that vanished or shrank since its size was read, or whose NAS fell asleep,
    ends the body early: the browser sees a short answer, and the connection is closed.

    Args:
        writer: The connection.
        part: What to send.

    Returns:
        True when the whole part was sent.
    """
    if not part.length:
        return True
    try:
        source = await in_time(
            part.path, partial(asyncio.to_thread, part.path.open, "rb")
        )
    except OSError:  # a `TimeoutError` too: the NAS is silent
        return False
    try:
        return await _send_chunks(writer, source, part)
    except OSError:
        return False
    finally:
        # Closing waits for the NAS too: in a thread, and no longer than a read.
        with contextlib.suppress(OSError):
            await in_time(part.path, partial(asyncio.to_thread, source.close))


async def _send_chunks(
    writer: asyncio.StreamWriter, source: BinaryIO, part: FilePart
) -> bool:
    """Send the chunks of a file opened.

    Args:
        writer: The connection.
        source: The file.
        part: What to send of it.

    Returns:
        True when the whole part was sent, False for a file that shrank.
    """
    await in_time(part.path, partial(asyncio.to_thread, source.seek, part.start))
    left = part.length
    while left > 0:
        read = partial(asyncio.to_thread, source.read, min(CHUNK, left))
        chunk = await in_time(part.path, read)
        if not chunk:
            return False
        writer.write(chunk)
        await writer.drain()
        left -= len(chunk)
    return True

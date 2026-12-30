"""Whether a file can be read now, and reads on a NAS that always end.

The run that serves a page registers what it knows of its folders (`register_away`,
`cli/context.build_runtime`); `review/away` says what is found here. A read on a NAS
goes through `in_time`: at most `SLOTS` at once, `READ_S` each, so that a NAS falling
asleep in the middle of one never takes every worker, nor the local photos with them
(0787).
"""

from __future__ import annotations

import asyncio
from typing import TYPE_CHECKING, Final

from media_hygiene.services.whereabouts import Whereabouts

if TYPE_CHECKING:
    from collections.abc import Awaitable, Callable
    from pathlib import Path

    from media_hygiene.services.runtime import Runtime
    from media_hygiene.services.whereabouts import AwayFolder

READ_S: Final = 10.0  # a disk of the NAS may have to spin up first
SLOTS: Final = 2  # fewer than the workers: the local photos keep theirs
# The one of this process: at most one, the last registered, with its reading slots.
_KNOWN: Final[list[tuple[Whereabouts, asyncio.Semaphore]]] = []


def register_away(whereabouts: Whereabouts) -> None:
    """Tell the pages of this run how to know a folder that cannot be read.

    Args:
        whereabouts: The folders of this run.
    """
    _KNOWN[:] = [(whereabouts, asyncio.Semaphore(SLOTS))]


def forget_away() -> None:
    """Forget it: every file is taken for readable."""
    _KNOWN.clear()


def whereabouts_of(runtime: Runtime) -> Whereabouts:
    """What this process knows of the folders of a run.

    Args:
        runtime: Settings, mount points and the mount table.

    Returns:
        The one registered, with what its NAS answered; a new one for another run.
    """
    if _KNOWN and _KNOWN[0][0].runtime is runtime:
        return _KNOWN[0][0]
    return Whereabouts(runtime)


async def away_host(host: str) -> AwayFolder | None:
    """Why a file cannot be read now, named as the user knows it.

    Args:
        host: Its host path.

    Returns:
        Its folder, or None: nothing known against reading it.
    """
    if not host or not _KNOWN:
        return None
    return await away_from(_KNOWN[0][0].runtime.mapper.to_container(host))


async def away_from(path: Path) -> AwayFolder | None:
    """Why a file cannot be read now.

    Args:
        path: The file, in the container.

    Returns:
        Its folder, or None: nothing known against reading it.
    """
    if not _KNOWN:
        return None
    return await asyncio.to_thread(_KNOWN[0][0].away, path)


async def in_time[T](path: Path, work: Callable[[], Awaitable[T]]) -> T:
    """Read a file, in a bounded time when it lies on a NAS.

    Args:
        path: The file, in the container.
        work: Reads it, in a thread or a worker.

    Returns:
        What `work` returns.

    Raises:
        TimeoutError: The NAS did not answer in time: `work` goes on alone, its place
            taken until it ends.
    """
    share = _KNOWN[0][0].share_of(path) if _KNOWN else None
    if share is None:
        return await work()
    whereabouts, slots = _KNOWN[0]
    async with asyncio.timeout(READ_S):
        await slots.acquire()
    reading = asyncio.ensure_future(work())
    reading.add_done_callback(lambda done: _ended(done, slots))
    done, _late = await asyncio.wait({reading}, timeout=READ_S)
    if not done:
        whereabouts.gate.silent(share)
        raise TimeoutError
    return reading.result()


def _ended[T](reading: asyncio.Future[T], slots: asyncio.Semaphore) -> None:
    """Give the place back; an error nobody waits for any more is not logged.

    Args:
        reading: The read.
        slots: The places.
    """
    slots.release()
    if not reading.cancelled():
        reading.exception()

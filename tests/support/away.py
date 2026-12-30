"""Folders of `mh` out of reach: the list it hands, a NAS mounted that sleeps."""

from __future__ import annotations

import json
from dataclasses import replace
from typing import TYPE_CHECKING, Final

from media_hygiene.paths.mounts import MountTable
from media_hygiene.paths.nas_gate import NasGate
from media_hygiene.services.folders_handed import HANDED_FOLDER, HANDED_NAME
from media_hygiene.services.whereabouts import Whereabouts
from tests.support.runtime import make_locations, make_runtime

if TYPE_CHECKING:
    from pathlib import Path

    from media_hygiene.services.runtime import Runtime

STICK: Final = "E:\\Photos"  # not plugged in
NAS_SILENT: Final = "\\\\NAS\\Old"  # silent when the server started: not mounted
NAS_MOUNTED: Final = "\\\\NAS\\Backup"  # answered then


def _asleep(_share: Path) -> None:
    """What reading a NAS switched off ends with."""
    raise OSError


def away_runtime(tmp_path: Path) -> Runtime:
    """A run whose stick is not plugged in, one NAS share mounted, one silent.

    Args:
        tmp_path: The temporary folder.

    Returns:
        The runtime, the list handed written in its cache folder.
    """
    locations = make_locations(tmp_path)
    folder = locations.cache_dir / HANDED_FOLDER
    folder.mkdir(parents=True, exist_ok=True)
    handed = {
        "version": 1,
        "checked": "2026-01-02T03:04:05Z",
        "photos": [
            {"path": "C:\\Photos", "state": "found"},
            {"path": STICK, "state": "absent"},
        ],
        "backups": [
            {"path": NAS_MOUNTED, "state": "answers"},
            {"path": NAS_SILENT, "state": "silent"},
        ],
        "quarantines": [],
    }
    (folder / HANDED_NAME).write_text(json.dumps(handed), encoding="utf-8")
    runtime = make_runtime(locations)
    points = {runtime.mapper.to_container(path) for path in ("C:\\Photos", NAS_MOUNTED)}
    for point in points:
        point.mkdir(parents=True)
    return replace(runtime, mounts=MountTable(frozenset(points)))


def asleep(runtime: Runtime) -> Whereabouts:
    """The same run once its mounted NAS fell asleep.

    Args:
        runtime: The run.

    Returns:
        What is known of its folders.
    """
    return Whereabouts(runtime, NasGate(_asleep))

"""*A restore tried* (0776), and the last push read from its listing too (0698)."""

from __future__ import annotations

import os
from datetime import datetime, timedelta
from typing import TYPE_CHECKING

import pytest

from media_hygiene.cli.safety_lines import Level
from media_hygiene.cli.safety_try import TRY_FRESH_DAYS
from media_hygiene.cli.status_safety import safety_of
from media_hygiene.services.nas_cover import NasCover
from media_hygiene.services.nas_cover_file import keep_cover
from media_hygiene.services.restore_note import RestoreTry, note_try
from media_hygiene.services.status import read_status
from tests.support.home_states import OLD_PUSH_RUN, old_push
from tests.support.indexed_photos import indexed_photos
from tests.support.nas_listing import listed
from tests.support.runtime import make_locations, make_runtime

if TYPE_CHECKING:
    from pathlib import Path

    from media_hygiene.cli.safety_lines import SafetyLine
    from media_hygiene.services.runtime import Runtime

NAS = r"\\NAS\backup_photos"  # where `old_push` pushed


@pytest.fixture
def runtime(tmp_path: Path) -> Runtime:
    """A library pushed long ago."""
    made = make_runtime(make_locations(tmp_path))
    old_push(made)
    return made


def _line(runtime: Runtime, number: int) -> SafetyLine:
    """A line of the card."""
    return safety_of(runtime, read_status(runtime))[number]


@pytest.mark.parametrize(
    ("made", "level"),
    [
        ((0, NAS, 20), Level.GOOD),
        ((TRY_FRESH_DAYS, NAS, 20), Level.WARN),
        ((0, NAS, 19), Level.BAD),
        ((0, NAS, 0), Level.BAD),
        ((0, r"E:\Backup", 20), Level.UNKNOWN),
    ],
)
def test_green_only_when_every_photo_came_back_from_the_last_target(
    runtime: Runtime, made: tuple[int, str, int], level: Level
) -> None:
    """Old: amber; a photo lost: red; another folder than the last push's: unknown."""
    days, target, good = made
    at = datetime.now().astimezone() - timedelta(days=days)
    note_try(runtime.locations.cache_dir, RestoreTry(at, target, 20, good))
    line = _line(runtime, 7)
    assert line.level is level
    assert line.step == "pull-try"


def test_never_tried_is_unknown_with_its_button(runtime: Runtime) -> None:
    """The card offers the try."""
    line = _line(runtime, 7)
    assert (line.level, line.step) == (Level.UNKNOWN, "pull-try")


def test_a_push_with_nothing_to_copy_is_the_last_push(runtime: Runtime) -> None:
    """It leaves no journal: the listing it kept says the backup is up to date."""
    assert _line(runtime, 0).level is Level.WARN
    now = datetime.now().astimezone()
    cache = runtime.locations.cache_dir
    keep_cover(cache, NasCover("20261231-100000", NAS, now, {}))
    assert _line(runtime, 0).level is Level.GOOD
    assert _line(runtime, 1).level is Level.GOOD
    keep_cover(cache, NasCover(OLD_PUSH_RUN, NAS, now, {}))  # the journal's own run
    assert _line(runtime, 0).level is Level.WARN


def test_the_photos_the_last_push_did_not_find_are_counted(
    runtime: Runtime, tmp_path: Path
) -> None:
    """From the listing, not from the dates."""
    index = runtime.index_file
    assert index is not None
    photos = tmp_path / "data" / "c" / "Photos"
    indexed_photos(index, photos, 3)
    for photo in photos.glob("*.jpg"):
        os.utime(photo, ns=(1, 1))  # as the index says
    listed(runtime.locations.cache_dir, sorted(photos.glob("*.jpg"))[:1], NAS)
    assert "2 files are not in that copy yet." in _line(runtime, 0).sub
    listed(runtime.locations.cache_dir, photos.glob("*.jpg"), NAS)
    assert "not in that copy" not in _line(runtime, 0).sub

"""The chapters of the pages no action of the catalog opens (`page_header`)."""

from __future__ import annotations

from typing import Final

from media_hygiene.cli.menu_entry import Doc

SETTINGS_DOC: Final = Doc("commands/home/", "#every-setting", "#tous-les-réglages")
AWAY_DOC: Final = Doc(
    "commands/home/",
    "#a-usb-stick-or-a-nas-that-comes-and-goes",
    "#une-clé-usb-ou-un-nas-qui-va-et-vient",
)
SLIDESHOW_DOC: Final = Doc("commands/slideshow/")  # ▶ Slideshow's *how* (0660)
SPACE_DOC: Final = Doc("commands/home/", "#disk-space", "#place-sur-le-disque")
TIDY_DOC: Final = Doc(
    "commands/home/", "#10-minutes-of-tidying", "#10-minutes-de-rangement"
)

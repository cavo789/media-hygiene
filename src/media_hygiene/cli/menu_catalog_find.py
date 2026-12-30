"""Stage 4: find a photo."""

from __future__ import annotations

from media_hygiene.cli.menu_entry import (
    Area,
    Doc,
    Field,
    Group,
    Kind,
    Risk,
    Space,
    Step,
)
from media_hygiene.cli.status_step import Slot
from media_hygiene.i18n import _


def find_steps() -> tuple[Step, ...]:
    """The actions of the find stage.

    Returns:
        Them, in order.
    """
    space = Space.FIND
    return (
        Step(
            "tags",
            space,
            _("Give your photos words"),
            _(
                "Their folders, their name, their date, their place, and what a "
                "local AI sees in them if you have one."
            ),
            "tags",
            Risk.SAFE,
            icon="tag",
            keywords=_("words tags labels ai"),
            doc=Doc("commands/tags/"),
            slot=Slot.TAGS,
            ai=True,
        ),
        Step(
            "spots",
            space,
            _("Name where your photos were taken"),
            _(
                "Landmark, town and regions, for the photos with a GPS position: "
                "offline, nothing leaves this PC. Then a search finds them."
            ),
            "spots",
            Risk.SAFE,
            icon="map",
            keywords=_("place landmark town region gps monument"),
            doc=Doc("commands/spots/"),
            inline=True,
        ),
        Step(
            "search",
            space,
            _("Library: find a photo"),
            _("A word, a place, a year, a person: with previews, in the browser."),
            "library",
            Risk.SAFE,
            Kind.PAGE,
            icon="search",
            keywords=_("library search look for find photo"),
            doc=Doc("commands/library/"),
        ),
        Step(
            "person",
            space,
            _("Name someone from a photo"),
            _("Its faces, then that person's photos to confirm, in the browser."),
            "person {photo}",
            Risk.SAFE,
            Kind.PAGE,
            icon="user",
            keywords=_("person face name who identify"),
            doc=Doc("commands/person/"),
            fields=(
                Field(
                    "photo",
                    _("The photo, as the Explorer shows its path"),
                    r"C:\Photos\IMG_0001.jpg",
                ),
            ),
        ),
        Step(
            "xmp",
            space,
            _("Carry the words into other photo software"),
            _(
                "digiKam, darktable, Lightroom, Immich: .xmp files next to the "
                "photos, never inside them."
            ),
            "xmp",
            Risk.UNDO,
            icon="file-xmp",
            keywords=_("xmp lightroom digikam darktable immich sidecar"),
            doc=Doc("commands/xmp/"),
            optional=True,
        ),
        Step(
            "inventory",
            space,
            _("All your photos in Excel"),
            _("From the cache alone: no file is read again."),
            "inventory",
            Risk.SAFE,
            icon="table",
            keywords=_("excel inventory csv table list"),
            doc=Doc("commands/inventory/"),
            optional=True,
        ),
    )


def find_area() -> Area:
    """The find stage, its groups and its guide.

    Returns:
        It.
    """
    return Area(
        Space.FIND,
        _("Find"),
        _("Find a photo"),
        _(
            "Give your photos words, then find them again by a word, a place, a "
            "year or a person."
        ),
        "search",
        (
            Group(_("The guide"), ("tags", "spots", "search"), numbered=True),
            Group(_("Go further"), ("person", "xmp", "inventory")),
        ),
        Doc("find/quick-guide/"),
        _("Find in short"),
        stage=4,
    )

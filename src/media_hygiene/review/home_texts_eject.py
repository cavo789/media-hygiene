"""The texts of a USB stick to remove, on the home page (0788)."""

from __future__ import annotations

from media_hygiene.i18n import _


def eject_texts() -> dict[str, str]:
    """The button, then where the drive stands.

    Returns:
        By key, in the language in use.
    """
    return {
        "ejectButton": _("Remove the USB stick ({drive}:)"),
        "ejectReleased": _(
            "{drive}: is released. Eject it now in Windows (the USB icon near the "
            "clock); this page then says that you can remove it."
        ),
        "ejectStuck": _(
            "Docker Desktop still holds {drive}: quit Docker Desktop, then eject the "
            "drive in Windows. Do not pull it out before."
        ),
        "ejectGone": _("Windows let go of {drive}: you can remove it."),
    }

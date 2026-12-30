"""*A restore tried*, the last line of *Are my photos safe?* (0776)."""

from __future__ import annotations

from typing import TYPE_CHECKING, Final

from media_hygiene.cli.safety_lines import Level, SafetyLine
from media_hygiene.cli.status_view import ago
from media_hygiene.i18n import _
from media_hygiene.services.push_place import host_parts

if TYPE_CHECKING:
    from media_hygiene.services.safety import SafetyFacts

# The catalog's action: `mh pull --try`.
_STEP: Final = "pull-try"
# A try older than this is said amber: twice a year is enough for a copy that `mh push`
# lists again at each run.
TRY_FRESH_DAYS: Final = 180


def drill_line(facts: SafetyFacts) -> SafetyLine:
    """The last restore tried: green only when every photo of it came back.

    Args:
        facts: What the card read.

    Returns:
        The line; unknown while none was tried on the folder of the last push.
    """
    title = _("A restore tried")
    tried = facts.tried
    if tried is None:
        sub = _("Never tried: 20 photos copied to a temporary folder, then compared.")
        return SafetyLine(Level.UNKNOWN, title, sub, _STEP)
    sub = _(
        "Last try: {ago}. {good} of {tried} photos came back, byte for byte."
    ).format(ago=ago(tried.at), good=tried.good, tried=tried.tried)
    if not tried.passed:
        return SafetyLine(Level.BAD, title, sub, _STEP)
    if facts.push is not None and not _inside(facts.push.host, tried.target):
        sub = _("The last try was on another folder, {target}.").format(
            target=tried.target
        )
        return SafetyLine(Level.UNKNOWN, title, sub, _STEP)
    old = (facts.now - tried.at).days >= TRY_FRESH_DAYS
    return SafetyLine(Level.WARN if old else Level.GOOD, title, sub, _STEP)


def _inside(host: str | None, folder: str) -> bool:
    """Tell whether a path of the last push is in the folder tried.

    Args:
        host: The path, as Windows writes it; None: that push said none.
        folder: The backup folder of the try.

    Returns:
        True when it is, or when nothing tells.
    """
    if host is None:
        return True
    parts = [part.casefold() for part in host_parts(host)]
    base = [part.casefold() for part in host_parts(folder)]
    return parts[: len(base)] == base

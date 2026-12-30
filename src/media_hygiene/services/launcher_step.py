"""What `mh` needs to run a step without its window: the channel is `step_channel`'s."""

from __future__ import annotations

from dataclasses import dataclass

from media_hygiene.i18n import _
from media_hygiene.services.launcher_menu import shell_safe
from media_hygiene.services.next_command import LAUNCHER_FUNCTION
from media_hygiene.services.step_channel import QUIET_VARIABLE, STEP_VARIABLE


@dataclass(frozen=True, slots=True)
class QuietStep:
    """The variables given to the containers, and the one line this window shows."""

    started: str  # holds `mh ${chosen}`
    knows: str = QUIET_VARIABLE  # to the home server: this `mh` runs quiet steps
    variable: str = STEP_VARIABLE  # to the step: its id


def quiet_step() -> QuietStep:
    """Translate the line of a step started from the page.

    Returns:
        It, ready to sit inside double quotes.
    """
    return QuietStep(
        started=shell_safe(
            _("Started from the page: {command}. Follow it, or stop it, on the page.")
        ).replace("{command}", f"{LAUNCHER_FUNCTION} ${{chosen}}")
    )

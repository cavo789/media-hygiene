"""A round of the page freeing a phone after the first: its ticks, the last one's end.

Once the ticked files left the phone, `mh` lists it again and the page comes back with
what is left (0729). The ticks of the last round are kept by the phone's path and size:
a folder renamed on the phone, or a file that changed its case (set aside meanwhile),
falls back to the defaults. What the last round did is read from the journal and from
the new listing (`services/phone_round.py`), never remembered.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from types import MappingProxyType
from typing import TYPE_CHECKING, Final

from pydantic import BaseModel, ConfigDict

from media_hygiene.services.phone_plan import PhoneCase

if TYPE_CHECKING:
    from collections.abc import Mapping

    from media_hygiene.services.phone_proof import Ticked

# A file as the last round showed it: its path below DCIM, its size, its case.
type TickKey = tuple[str, int, PhoneCase]


class PhoneRound(BaseModel):
    """What became of the files ticked in the last round."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    deleted: int  # journaled `done`, and no longer listed on the phone
    freed: int  # their bytes
    stay: int  # still listed on the phone
    elsewhere: int  # neither: the window of `mh` says where each one is


@dataclass(frozen=True, slots=True)
class RoundBefore:
    """The ticks of the last round, and what it did; both empty on the first page."""

    ticks: Mapping[TickKey, bool] = field(default_factory=lambda: MappingProxyType({}))
    said: PhoneRound | None = None

    def tick(self, ticked: Ticked) -> bool:
        """Whether a file is ticked when the page opens.

        Args:
            ticked: The file, as the plan names it now.

        Returns:
            Its tick of the last round; else True, but for a file set aside before.
        """
        file = ticked.file
        key = (file.path.as_posix(), file.size, ticked.case)
        return self.ticks.get(key, ticked.case is not PhoneCase.SET_ASIDE)


FIRST_ROUND: Final = RoundBefore()

"""The step a page sends (`POST /api/step`), and what running it needs."""

from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING

from pydantic import BaseModel, ConfigDict, Field

from media_hygiene.review.step_answer import StepAnswer  # pydantic reads it

if TYPE_CHECKING:
    from collections.abc import Callable
    from pathlib import Path

    from media_hygiene.review.ending import Ending
    from media_hygiene.review.home_views import HomeState


class Chosen(BaseModel):
    """The step chosen: its number and command, or its name (and its fields)."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    number: int | None = None
    command: str = ""
    name: str = ""
    fields: dict[str, str] = Field(default_factory=dict)
    answer: StepAnswer | None = None  # to the page's question (0586)


@dataclass(frozen=True, slots=True)
class StepDoor:
    """What a step chosen needs: the state, the end, where the words go."""

    state: Callable[[], HomeState]
    ending: Ending
    reports_dir: Path
    relays_steps: bool = False  # `mh` runs the step `STEP_EXIT_BASE + n` names
    relays_fields: bool = False  # `mh` also runs the words of the one-shot file
    keeps: bool = False  # `mh` keeps the server up and runs a console step beside it

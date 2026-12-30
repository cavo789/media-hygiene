"""The user's answer to the page's question, sent with a step that writes (0586)."""

from __future__ import annotations

from enum import StrEnum
from typing import TYPE_CHECKING, Final

from pydantic import BaseModel, ConfigDict

from media_hygiene.services.step_channel import confirmed

if TYPE_CHECKING:
    from media_hygiene.review.home_parts import HomeAsk

# `sort`: the latest month alone, as the question in the window offers it (0640).
_TRIAL: Final = ("--trial", "latest")


class Choice(StrEnum):
    """What the user chose."""

    YES = "yes"
    TRIAL = "trial"


class StepAnswer(BaseModel):
    """The choice, and the title it answers: that title holds the count shown."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    choice: Choice
    asked: str


def answered(
    words: tuple[str, ...], ask: HomeAsk | None, answer: StepAnswer
) -> tuple[str, ...] | None:
    """The words of a step once its question is answered.

    Args:
        words: The command's words, without `mh`.
        ask: The question as it reads now.
        answer: The answer.

    Returns:
        Them, asking nothing more when the user answered this very question; None when
        the count changed since the page showed it.
    """
    if ask is None or ask.title != answer.asked:
        return None
    if answer.choice is Choice.TRIAL and ask.trial:
        words = (*words, *_TRIAL)
    return confirmed(words)

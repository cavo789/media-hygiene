"""The page's one question before *Apply now*, run without the window of `mh` (0586)."""

from __future__ import annotations

from http import HTTPStatus
from typing import TYPE_CHECKING

from pydantic import BaseModel, ConfigDict, ValidationError

from media_hygiene.review.apply_relay import step_words
from media_hygiene.review.http import Response
from media_hygiene.review.serving import json_response
from media_hygiene.review.step_answer import StepAnswer, answered
from media_hygiene.review.step_watch import keep_step

if TYPE_CHECKING:
    from media_hygiene.review.apply_api import ApplyStep
    from media_hygiene.review.apply_relay import ApplyRelay


class _Applied(BaseModel):
    """`POST /api/apply`: nothing, then the answer to the page's question."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    answer: StepAnswer | None = None


async def asked_first(relay: ApplyRelay, step: ApplyStep, body: bytes) -> Response:
    """Ask in the page, then run the step without the window of `mh` (0586).

    Args:
        relay: The reports folder.
        step: The step, its question filled.
        body: `{}`, then the answer to the question.

    Returns:
        The question (`ask`) until this very one is answered: a choice added on another
        page meanwhile is asked again; then the step, running.
    """
    try:
        given = _Applied.model_validate_json(body).answer
    except ValidationError:
        return Response(HTTPStatus.BAD_REQUEST)
    words = (
        None if given is None else answered(step_words(step.command), step.ask, given)
    )
    if words is None:
        asked = None if step.ask is None else step.ask.model_dump()
        return json_response(HTTPStatus.OK, {"ask": asked})
    return await keep_step(relay.reports_dir, words, step.command)

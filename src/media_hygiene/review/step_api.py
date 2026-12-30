"""The routes of a quiet step (0506, 0586): what it prints, and its Stop.

`GET /api/step/output` gives the end of its output, `POST /api/step/stop` (its id) asks
it to end as Ctrl+C would (`services/step_channel`). Both are the PC's alone: the output
names files, and a phone only sees how far a step is (`GET /api/step`, `lan_paths`).
"""

from __future__ import annotations

import asyncio
from http import HTTPStatus
from typing import TYPE_CHECKING, Final

from pydantic import BaseModel, ConfigDict, ValidationError

from media_hygiene.i18n import _
from media_hygiene.review.http import Response
from media_hygiene.review.serving import json_response, refused_post
from media_hygiene.review.step_files import StepState, read_state
from media_hygiene.services.step_channel import ask_stop
from media_hygiene.services.step_output import read_output

if TYPE_CHECKING:
    from pathlib import Path

    from media_hygiene.review.http import Request

STEP_OUTPUT_PATH: Final = "/api/step/output"
STEP_STOP_PATH: Final = "/api/step/stop"


class _Stopped(BaseModel):
    """`POST /api/step/stop`: the step the page shows, never "whatever runs"."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    id: str


async def step_route(folder: Path, request: Request) -> Response | None:
    """Answer one of the two routes.

    Args:
        folder: The reports folder.
        request: The request.

    Returns:
        The response; None for any other path.
    """
    if request.path == STEP_OUTPUT_PATH and request.method == "GET":
        text = await asyncio.to_thread(read_output, folder)
        return json_response(HTTPStatus.OK, {"output": text})
    if request.path == STEP_STOP_PATH:
        return refused_post(request) or await _stop(folder, request)
    return None


async def _stop(folder: Path, request: Request) -> Response:
    """Ask a step to stop, when it is the one running and it can be stopped.

    Args:
        folder: The reports folder.
        request: The request.

    Returns:
        200 once asked; 409 when that step does not run, or runs on the host.
    """
    try:
        step = _Stopped.model_validate_json(request.body).id
    except ValidationError:
        return Response(HTTPStatus.BAD_REQUEST)
    state = await asyncio.to_thread(read_state, folder)
    active = state["state"] in {StepState.WAITING, StepState.RUNNING}
    if state["id"] != step or not active:
        message = _("This step has ended already.")
        return json_response(HTTPStatus.CONFLICT, {"error": message})
    if not state.get("stops"):
        message = _("This step cannot be stopped from the page.")
        return json_response(HTTPStatus.CONFLICT, {"error": message})
    try:
        await asyncio.to_thread(ask_stop, folder, step)
    except OSError:
        message = _(
            "The reports folder cannot be written: stop it in the window of mh."
        )
        return json_response(HTTPStatus.CONFLICT, {"error": message})
    return json_response(HTTPStatus.OK, {"id": step})

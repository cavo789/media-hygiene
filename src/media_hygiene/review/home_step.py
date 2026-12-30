"""`POST /api/step`: end the home server so that `mh` runs the step chosen.

A step of `mh menu` is sent as its number and command, run only when the menu still
gives that command: its words go into the one-shot file when `mh` reads it (0354), and
the server ends as for a step with fields; else it ends with `STEP_EXIT_BASE + n`, and
`mh` reads step `n` from `mh menu`, a container of its own. A step with fields
is sent as its name and its values: they are checked, written into the one-shot file
(`home_fields`), and the server ends with `STEP_EXIT_BASE + FIELDS_STEP`. With an `mh`
that keeps the server up, a console step is handed over without ending (`step_watch`,
0355). Each needs
a JSON body: a page of another site cannot send one without the browser asking first.
"""

from __future__ import annotations

import asyncio
from http import HTTPStatus
from typing import TYPE_CHECKING

from pydantic import ValidationError

from media_hygiene.cli.menu_steps import full_catalog
from media_hygiene.i18n import _
from media_hygiene.review.album_show import kept_answer
from media_hygiene.review.apply_relay import step_words
from media_hygiene.review.home_fields import (
    FieldError,
    checked_words,
    named_step,
    shown,
    write_step,
)
from media_hygiene.review.home_views import FIELDS_STEP, STEP_EXIT_BASE
from media_hygiene.review.http import Response
from media_hygiene.review.serving import json_response, refused_post
from media_hygiene.review.step_answer import answered
from media_hygiene.review.step_door import Chosen, StepDoor
from media_hygiene.review.step_watch import keep_step, runs_beside, served_here

if TYPE_CHECKING:
    from media_hygiene.review.http import Request


async def step_response(door: StepDoor, request: Request) -> Response:
    """End the server with the code of the step chosen, when it may run.

    Args:
        door: The state, the end, the reports folder, what `mh` relays.
        request: `POST /api/step`.

    Returns:
        The step about to run; 409 when the steps changed or `mh` would not run it,
        422 for a value refused (the server then keeps serving).
    """
    refused = refused_post(request)
    if refused is not None:
        return refused
    if not door.relays_steps:
        message = _("This mh does not run the steps of the page: type the command.")
        return json_response(HTTPStatus.CONFLICT, {"error": message})
    try:
        chosen = Chosen.model_validate_json(request.body)
    except ValidationError:
        return Response(HTTPStatus.BAD_REQUEST)
    pending = (  # an album's show here (0417), or `mh` busy
        kept_answer(door.reports_dir, chosen.name, chosen.fields)
        if door.keeps
        else None
    )
    if pending is not None:
        return pending
    if chosen.name and not chosen.fields:  # a step named by a report (0310)
        found = named_step(await asyncio.to_thread(door.state), chosen.name)
        given = {"number": found[0], "command": found[1], "name": ""} if found else {}
        chosen = chosen.model_copy(update=given)
    if chosen.name:
        return await _with_fields(door, chosen)
    return await _numbered(door, chosen)


async def _numbered(door: StepDoor, chosen: Chosen) -> Response:
    """Hand over a step of `mh menu`, when the menu still gives that command.

    Args:
        door: The state, the end, the reports folder, what `mh` relays.
        chosen: The step's number and command.

    Returns:
        The step about to run, or kept beside the server; 409 when the steps changed.
    """
    state = await asyncio.to_thread(door.state)
    number = chosen.number or 0
    command = state.command_of(number)
    if not number or command is None or command != chosen.command:
        return _changed()
    words = step_words(command)
    if chosen.answer is not None:  # to the page's question (0586)
        action = next(each for each in state.actions if each.number == number)
        agreed = answered(words, action.ask, chosen.answer)
        if agreed is None:
            return _changed()
        words = agreed
    page = served_here(words) if door.keeps else None
    if page is not None:  # served by this very server (0356): the tab goes there
        return json_response(HTTPStatus.OK, {"page": page, "command": command})
    if door.keeps and runs_beside(words):
        return await keep_step(door.reports_dir, words, command)
    door.ending.end(STEP_EXIT_BASE + await _handed(door, number, words))
    return json_response(HTTPStatus.OK, {"number": number, "command": command})


async def _handed(door: StepDoor, number: int, words: tuple[str, ...]) -> int:
    """Hand a step of the menu to `mh`: its words in the one-shot file when it reads it.

    `mh` then runs them at once, without running `mh menu` in a container of its own
    to learn which command step `n` is: 2.1 to 2.5 s per click (measured on Windows,
    0354). Else, or when the file cannot be written, its number, as before.

    Args:
        door: The reports folder, what `mh` relays.
        number: The step's number in `mh menu`.
        words: Its words, without `mh`.

    Returns:
        The code to end with, less `STEP_EXIT_BASE`.
    """
    if not door.relays_fields:
        return number
    try:
        await asyncio.to_thread(write_step, door.reports_dir, words)
    except OSError:
        return number
    return FIELDS_STEP


async def _with_fields(door: StepDoor, chosen: Chosen) -> Response:
    """Check the words of a form, hand them to `mh`, then end.

    Args:
        door: The end, the reports folder, what `mh` relays.
        chosen: The step's name and values.

    Returns:
        The command about to run; 422 for a value refused, 409 when `mh` cannot
        take the words (the command to copy is sent instead).
    """
    try:
        step = full_catalog().step(chosen.name)
        words = checked_words(step, chosen.fields)
    except KeyError:
        return Response(HTTPStatus.BAD_REQUEST)
    except FieldError as error:
        return json_response(HTTPStatus.UNPROCESSABLE_ENTITY, {"error": str(error)})
    command = shown(words)
    if chosen.answer is not None:  # to the page's question (0586)
        action = (await asyncio.to_thread(door.state)).action(chosen.name)
        agreed = answered(words, action.ask if action else None, chosen.answer)
        if agreed is None:
            return _changed()
        words = agreed
    if not door.relays_fields:
        message = _("This mh does not take the words of a form: copy the command.")
        return json_response(
            HTTPStatus.CONFLICT, {"error": message, "command": command}
        )
    return await _written(door, words, command)


async def _written(door: StepDoor, words: tuple[str, ...], command: str) -> Response:
    """Hand the words of a form to `mh`: beside the server, or once it has ended.

    Args:
        door: The end, the reports folder, whether `mh` keeps the server up.
        words: The command's words, checked.
        command: The command as the page shows it.

    Returns:
        The command about to run; 409 when the folder cannot be written.
    """
    if door.keeps and runs_beside(words):
        return await keep_step(door.reports_dir, words, command)
    try:
        await asyncio.to_thread(write_step, door.reports_dir, words)
    except OSError:
        message = _("The reports folder cannot be written: copy the command.")
        return json_response(
            HTTPStatus.CONFLICT, {"error": message, "command": command}
        )
    door.ending.end(STEP_EXIT_BASE + FIELDS_STEP)
    return json_response(HTTPStatus.OK, {"command": command})


def _changed() -> Response:
    """Refuse a step, or an answer, the page no longer shows as it is now.

    Returns:
        409 with the reason: the page reads its state again.
    """
    message = _("The steps changed since the page was shown: here they are.")
    return json_response(HTTPStatus.CONFLICT, {"error": message})

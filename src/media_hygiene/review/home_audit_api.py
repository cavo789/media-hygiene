"""`POST /api/audit`: start the audit the home page runs itself, or stop it."""

from __future__ import annotations

import asyncio
from enum import StrEnum
from http import HTTPStatus
from typing import TYPE_CHECKING, Final

from pydantic import BaseModel, ConfigDict, ValidationError

from media_hygiene.i18n import _
from media_hygiene.review.http import ContentType, Response
from media_hygiene.review.serving import json_response, refused_post

if TYPE_CHECKING:
    from media_hygiene.review.http import Request
    from media_hygiene.services.home_audit import HomeAudit

AUDIT_PATH: Final = "/api/audit"


class AuditAction(StrEnum):
    """What `POST /api/audit` asks."""

    START = "start"
    STOP = "stop"


class _AuditAsked(BaseModel):
    """`POST /api/audit`: start or stop the audit."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    action: AuditAction


async def audit_response(audit: HomeAudit, request: Request) -> Response:
    """Start the audit, or stop it.

    Args:
        audit: The audit the page runs.
        request: `POST /api/audit`.

    Returns:
        The audit's state; 409 when one already runs.
    """
    refused = refused_post(request)
    if refused is not None:
        return refused
    try:
        asked = _AuditAsked.model_validate_json(request.body)
    except ValidationError:
        return Response(HTTPStatus.BAD_REQUEST)
    if asked.action is AuditAction.STOP:
        await asyncio.to_thread(audit.stop)
    elif not audit.start():
        message = _("An audit already runs: wait for its end, or stop it.")
        return json_response(HTTPStatus.CONFLICT, {"error": message})
    body = audit.state().model_dump_json().encode()
    return Response(HTTPStatus.OK, body, ContentType.JSON)

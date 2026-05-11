"""Release preparation API."""

from __future__ import annotations

from typing import Annotated, Any

from fastapi import APIRouter, Depends
from pydantic import BaseModel

from apps.api.dependencies import get_agent_service
from apps.api.services.agent_invocation_service import AgentInvocationService

router = APIRouter(prefix="/releases", tags=["releases"])


class ReleasePrepareRequest(BaseModel):
    session_id: str
    repo: str
    notes: str | None = None


@router.post("/prepare")
def prepare_release(
    body: ReleasePrepareRequest,
    service: Annotated[AgentInvocationService, Depends(get_agent_service)],
) -> dict[str, Any]:
    message = body.notes or "Prepare next release with governance checks."
    payload = {
        "session_id": body.session_id,
        "repo": body.repo,
        "message": message,
        "user": {},
    }
    return service.invoke(payload)

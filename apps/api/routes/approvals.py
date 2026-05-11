"""Human approval recording endpoint."""

from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, Depends
from pydantic import BaseModel

from apps.api.config import Settings, get_settings
from apps.api.services.approval_service import ApprovalService

router = APIRouter(prefix="/approvals", tags=["approvals"])


class ApprovalRequest(BaseModel):
    tool: str
    user_id: str
    repo: str
    approved: bool = True


def get_approval_service(settings: Annotated[Settings, Depends(get_settings)]) -> ApprovalService:
    return ApprovalService(settings)


@router.post("")
def record_approval(
    body: ApprovalRequest,
    service: Annotated[ApprovalService, Depends(get_approval_service)],
) -> dict:
    return service.record(tool=body.tool, user_id=body.user_id, repo=body.repo, approved=body.approved)

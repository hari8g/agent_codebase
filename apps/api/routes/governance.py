"""Governance review API."""

from __future__ import annotations

from typing import Any

from fastapi import APIRouter
from pydantic import BaseModel, Field

from langgraph_agent.governance_policy import governance_precheck_summary

router = APIRouter(prefix="/governance", tags=["governance"])


class GovernanceReviewRequest(BaseModel):
    intent: str = "governance_review"
    plan_text: str = Field(..., description="Free-text plan or PR description payload")


@router.post("/review")
def governance_review(body: GovernanceReviewRequest) -> dict[str, Any]:
    summary = governance_precheck_summary(body.plan_text, intent=body.intent)
    return {"result": summary}

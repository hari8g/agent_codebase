"""Auth-related Pydantic models."""

from __future__ import annotations

from pydantic import BaseModel, Field


class UserClaims(BaseModel):
    """User identity extracted from JWT or mock auth."""

    user_id: str
    email: str
    role: str
    permissions: list[str] = Field(default_factory=list)
    tenant_id: str | None = None

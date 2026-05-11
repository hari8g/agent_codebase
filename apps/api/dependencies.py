"""FastAPI dependency providers."""

from __future__ import annotations

from typing import Annotated

from fastapi import Depends, Header

from apps.api.config import Settings, get_settings
from apps.api.services.agent_invocation_service import AgentInvocationService


def get_agent_service(settings: Annotated[Settings, Depends(get_settings)]) -> AgentInvocationService:
    return AgentInvocationService(settings=settings)


def optional_auth_token(authorization: str | None = Header(default=None)) -> str | None:
    if not authorization:
        return None
    if authorization.lower().startswith("bearer "):
        return authorization.split(" ", 1)[1].strip()
    return authorization

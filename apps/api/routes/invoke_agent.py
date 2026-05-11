"""Agent invocation endpoint."""

from __future__ import annotations

from typing import Annotated, Any

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel

from apps.api.auth.cognito_jwt_verifier import CognitoJWTVerifier, decode_mock_token
from apps.api.auth.models import UserClaims
from apps.api.config import Settings, get_settings
from apps.api.dependencies import get_agent_service, optional_auth_token
from apps.api.services.agent_invocation_service import AgentInvocationService

router = APIRouter(prefix="/agent", tags=["agent"])


class InvokeAgentRequest(BaseModel):
    session_id: str
    repo: str
    message: str
    branch: str | None = None
    user: dict[str, Any] | None = None


def _authenticate(token: str | None, settings: Settings) -> UserClaims:
    if settings.mock_auth:
        if token and token.startswith("mock."):
            return decode_mock_token(token)
        return UserClaims(
            user_id="local-user",
            email="lead@example.com",
            role="engineering_lead",
            permissions=["repo:read", "repo:write", "pr:create", "pr:comment", "ci:run", "docs:write", "release:create"],
        )
    if not token:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="missing bearer token")
    verifier = CognitoJWTVerifier()
    return verifier.verify(token)


@router.post("/invoke")
def invoke_agent_route(
    body: InvokeAgentRequest,
    settings: Annotated[Settings, Depends(get_settings)],
    service: Annotated[AgentInvocationService, Depends(get_agent_service)],
    token: Annotated[str | None, Depends(optional_auth_token)],
) -> dict[str, Any]:
    claims = _authenticate(token, settings)
    user_payload = body.user or {
        "user_id": claims.user_id,
        "email": claims.email,
        "role": claims.role,
        "permissions": claims.permissions,
    }
    payload = {
        "session_id": body.session_id,
        "repo": body.repo,
        "message": body.message,
        "branch": body.branch,
        "user": user_payload,
    }
    return service.invoke(payload)

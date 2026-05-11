"""Cognito-style JWT verification (mockable for local development)."""

from __future__ import annotations

import os
from typing import Any

import jwt
from jwt import PyJWKClient

from apps.api.auth.models import UserClaims


class CognitoJWTVerifier:
    """Validates JWTs issued by Amazon Cognito (or compatible OIDC providers).

    In ``MOCK_AUTH=true`` mode the API bypasses network JWKS fetches.
    """

    def __init__(self, issuer: str | None = None, audience: str | None = None) -> None:
        self.issuer = issuer or os.getenv("COGNITO_ISSUER", "")
        self.audience = audience or os.getenv("COGNITO_AUDIENCE", "")
        self._jwks_client: PyJWKClient | None = None
        if self.issuer:
            self._jwks_client = PyJWKClient(f"{self.issuer}/.well-known/jwks.json")

    def verify(self, token: str) -> UserClaims:
        """Decode and validate token; raises ``jwt.PyJWTError`` on failure."""

        if not token:
            raise ValueError("missing token")
        if self._jwks_client is None:
            raise RuntimeError("COGNITO_ISSUER not configured for JWT verification")
        signing_key = self._jwks_client.get_signing_key_from_jwt(token)
        payload = jwt.decode(
            token,
            signing_key.key,
            algorithms=["RS256"],
            audience=self.audience or None,
            issuer=self.issuer,
        )
        return UserClaims(
            user_id=str(payload.get("sub", "")),
            email=str(payload.get("email", "")),
            role=str(payload.get("custom:role", "viewer")),
            permissions=list(payload.get("custom:permissions", []) or []),
            tenant_id=payload.get("custom:tenant_id"),
        )


def decode_mock_token(token: str) -> UserClaims:
    """Parse a non-standard local token ``mock.<user_id>.<role>``."""

    parts = token.split(".")
    if len(parts) >= 3 and parts[0] == "mock":
        return UserClaims(user_id=parts[1], email=f"{parts[1]}@local.dev", role=parts[2], permissions=[])
    raise ValueError("invalid mock token format")

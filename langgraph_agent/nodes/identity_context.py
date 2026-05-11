"""Derive user identity and permissions for downstream gates."""

from __future__ import annotations

import os
from typing import Any

from observability.langfuse_client import get_trace_client


def _default_permissions_for_role(role: str) -> list[str]:
    base = {
        "viewer": ["repo:read"],
        "developer": ["repo:read", "repo:write", "pr:create", "ci:run"],
        "engineering_lead": [
            "repo:read",
            "repo:write",
            "pr:create",
            "pr:comment",
            "ci:run",
            "docs:write",
            "release:create",
        ],
        "release_manager": [
            "repo:read",
            "repo:write",
            "pr:create",
            "pr:comment",
            "ci:run",
            "docs:write",
            "release:create",
            "deploy:staging",
            "deploy:production",
        ],
        "admin": [
            "repo:read",
            "repo:write",
            "repo:admin",
            "pr:create",
            "pr:comment",
            "ci:run",
            "docs:write",
            "release:create",
            "deploy:staging",
            "deploy:production",
        ],
    }
    return base.get(role, base["engineering_lead"])


def run(state: dict[str, Any]) -> dict[str, Any]:
    mock = os.getenv("MOCK_AUTH", "true").lower() == "true"
    if mock:
        user = {
            "user_id": os.getenv("DEFAULT_USER_ID", "local-user"),
            "email": os.getenv("DEFAULT_USER_EMAIL", "lead@example.com"),
            "role": os.getenv("DEFAULT_USER_ROLE", "engineering_lead"),
            "permissions": _default_permissions_for_role(
                os.getenv("DEFAULT_USER_ROLE", "engineering_lead")
            ),
            "tenant_id": "tenant-local",
            "project_access": [state.get("repo", "demo-repo")],
        }
    else:
        user = state.get("user_context") or {}
        role = user.get("role", "viewer")
        user = {
            **user,
            "permissions": user.get("permissions") or _default_permissions_for_role(role),
        }

    trace = get_trace_client()
    trace.trace_node(
        state.get("trace_id", ""),
        session_id=state.get("session_id", ""),
        user_id=user.get("user_id", ""),
        repo=state.get("repo", ""),
        node_name="identity_context",
        input_summary=state.get("user_message", "")[:200],
        output_summary=f"role={user.get('role')}",
        latency_ms=0.1,
    )
    steps = state.get("trace_steps", []) + [{"step": "identity_context", "role": user.get("role")}]
    return {"user_context": user, "trace_steps": steps}

"""AgentCore entrypoint wrapping the governed LangGraph agent."""

from __future__ import annotations

import json
import os
import uuid
from typing import Any

from langgraph_agent.graph import run_agent_graph


def invoke_agent(payload: dict[str, Any]) -> dict[str, Any]:
    """Invoke the LangGraph engineering agent (hosted by AgentCore in cloud deployments).

    Args:
        payload: Must include ``session_id``, ``message`` (or ``user_message``), ``repo``, and ``user`` dict.

    Returns:
        Structured response including ``intent``, ``plan``, ``governance``, ``tool_results``,
        ``requires_human_approval``, and ``final_response``.
    """

    user = payload.get("user") or {}
    message = payload.get("message") or payload.get("user_message") or ""
    session_id = payload.get("session_id", str(uuid.uuid4()))
    repo = payload.get("repo", "demo-repo")

    initial: dict[str, Any] = {
        "session_id": session_id,
        "user_message": message,
        "repo": repo,
        "branch": payload.get("branch"),
        "user_context": {
            "user_id": user.get("user_id", os.getenv("DEFAULT_USER_ID", "local-user")),
            "email": user.get("email", os.getenv("DEFAULT_USER_EMAIL", "lead@example.com")),
            "role": user.get("role", os.getenv("DEFAULT_USER_ROLE", "engineering_lead")),
            "permissions": user.get("permissions", []),
            "tenant_id": user.get("tenant_id"),
            "project_access": user.get("project_access", [repo]),
        },
        "human_approvals": payload.get("human_approvals", []),
    }

    result = run_agent_graph(initial)
    final = result.get("final_response", {})
    return {
        "request_id": result.get("request_id"),
        "intent": result.get("intent"),
        "secondary_intents": result.get("secondary_intents", []),
        "plan": result.get("plan", {}),
        "governance": {
            "precheck": result.get("governance_precheck", {}),
            "postcheck": result.get("governance_postcheck", {}),
        },
        "tool_results": result.get("tool_results", []),
        "requires_human_approval": result.get("requires_human_approval", False),
        "approval_reason": result.get("approval_reason"),
        "final_response": final,
        "trace_steps": result.get("trace_steps", []),
    }


def main() -> None:
    sample = {
        "session_id": "sess_123",
        "user": {
            "user_id": "u_001",
            "email": "lead@example.com",
            "role": "engineering_lead",
            "permissions": ["repo:read", "pr:create", "ci:run"],
        },
        "repo": "fms-platform",
        "message": "Add CSV export to the downtime report and prepare it for next release.",
    }
    print(json.dumps(invoke_agent(sample), indent=2))


if __name__ == "__main__":
    main()

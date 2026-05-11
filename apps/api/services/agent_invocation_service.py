"""Bridge HTTP payloads to the AgentCore-compatible LangGraph runtime."""

from __future__ import annotations

import uuid
from typing import Any

from apps.api.config import Settings
from observability.langfuse_client import get_trace_client
from agentcore_runtime.agent import invoke_agent


class AgentInvocationService:
    """Coordinates tracing, auth context, and agent invocation."""

    def __init__(self, settings: Settings) -> None:
        self._settings = settings

    def invoke(self, payload: dict[str, Any], *, human_approvals: list[str] | None = None) -> dict[str, Any]:
        request_id = str(uuid.uuid4())
        trace = get_trace_client()
        user = payload.get("user") or {}
        trace_id = trace.start_trace(
            request_id=request_id,
            session_id=str(payload.get("session_id", "")),
            user_id=str(user.get("user_id", "")),
            repo=str(payload.get("repo", "")),
            name="api_invoke",
            metadata={"path": "POST /agent/invoke"},
        )
        enriched = {
            **payload,
            "request_id": request_id,
            "trace_id": trace_id,
            "human_approvals": human_approvals or [],
        }
        try:
            result = invoke_agent(enriched)
        except Exception as exc:  # pragma: no cover - defensive
            trace.trace_error(
                trace_id,
                session_id=str(payload.get("session_id", "")),
                user_id=str(user.get("user_id", "")),
                repo=str(payload.get("repo", "")),
                where="AgentInvocationService.invoke",
                message=str(exc),
            )
            raise
        trace.end_trace(trace_id, output_summary=str(result.get("final_response", {}).get("summary", ""))[:500])
        return result

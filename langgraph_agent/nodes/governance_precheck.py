"""Evaluate plan text against governance policies before tools run."""

from __future__ import annotations

from typing import Any

from observability.langfuse_client import get_trace_client
from langgraph_agent.governance_policy import governance_precheck_summary


def run(state: dict[str, Any]) -> dict[str, Any]:
    plan_text = " ".join(
        str(part)
        for part in [
            state.get("user_message", ""),
            " ".join(state.get("plan", {}).get("implementation_steps", [])),
            state.get("plan", {}).get("summary", ""),
        ]
    )
    summary = governance_precheck_summary(plan_text, intent=state.get("intent", "unknown"))
    trace = get_trace_client()
    trace.trace_governance_decision(
        state.get("trace_id", ""),
        session_id=state.get("session_id", ""),
        user_id=state.get("user_context", {}).get("user_id", ""),
        repo=state.get("repo", ""),
        decision="allowed" if summary["allowed"] else "blocked",
        reasons=summary.get("reasons", []),
        latency_ms=0.3,
    )
    steps = state.get("trace_steps", []) + [{"step": "governance_precheck", **summary}]
    return {"governance_precheck": summary, "trace_steps": steps}

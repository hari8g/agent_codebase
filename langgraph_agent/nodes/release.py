"""Prepare release artifacts without performing real deployments."""

from __future__ import annotations

from typing import Any

from langgraph_agent.memory.release_memory import ReleaseMemory


def run(state: dict[str, Any]) -> dict[str, Any]:
    intents = {state.get("intent"), *state.get("secondary_intents", [])}
    if not (
        state.get("task_classification") == "release_management"
        or "release_prepare" in intents
        or state.get("intent") == "release_prepare"
    ):
        summary = {"skipped": True}
        steps = state.get("trace_steps", []) + [{"step": "release", **summary}]
        return {"release_results": summary, "trace_steps": steps}

    rm = ReleaseMemory()
    candidate = rm.create_release_candidate(
        state.get("repo", ""),
        "1.4.0-rc1",
        changes=state.get("plan", {}).get("implementation_steps", []),
    )
    summary = {
        "candidate": candidate,
        "changelog": "Updated in mock mode",
        "rollback_plan": rm.get_rollback_plan(state.get("repo", ""), "1.4.0-rc1"),
        "note": "No deployment performed (safe default).",
    }
    steps = state.get("trace_steps", []) + [{"step": "release", "candidate": summary["candidate"]}]
    return {"release_results": summary, "trace_steps": steps}

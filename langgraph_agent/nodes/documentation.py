"""Recommend or execute documentation updates."""

from __future__ import annotations

from typing import Any


def run(state: dict[str, Any]) -> dict[str, Any]:
    intents = {state.get("intent"), *state.get("secondary_intents", [])}
    if "documentation_update" not in intents and state.get("task_classification") != "documentation":
        summary = {"skipped": True}
    else:
        summary = {
            "pages": ["docs/api/reports.md", "README.md"],
            "note": "Documentation updates recommended; executed via tool registry in non-mock flows.",
        }
    steps = state.get("trace_steps", []) + [{"step": "documentation", **summary}]
    return {"documentation_results": summary, "trace_steps": steps}

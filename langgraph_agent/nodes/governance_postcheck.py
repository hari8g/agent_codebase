"""Post-execution governance scoring."""

from __future__ import annotations

from typing import Any


def run(state: dict[str, Any]) -> dict[str, Any]:
    score = 8.5
    fixes: list[str] = []
    if not state.get("validation_results", {}).get("passed", True):
        score -= 2.0
        fixes.append("Address failing tests or lint")
    if state.get("security_results", {}).get("blocked"):
        score = min(score, 3.0)
        fixes.append("Resolve critical security findings before merge")

    summary = {"score": round(score, 1), "required_fixes": fixes, "gates": ["green_ci", "security_scan_passed"]}
    steps = state.get("trace_steps", []) + [{"step": "governance_postcheck", **summary}]
    return {"governance_postcheck": summary, "trace_steps": steps}

"""Produce structured plans (mock LLM + deterministic templates)."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from langgraph_agent.llm import get_llm

_PROMPTS = Path(__file__).resolve().parents[1] / "prompts"


def _load_prompt(name: str) -> str:
    path = _PROMPTS / name
    if path.exists():
        return path.read_text(encoding="utf-8")
    return ""


def run(state: dict[str, Any]) -> dict[str, Any]:
    llm = get_llm()
    system = _load_prompt("planning.md") or "You are a principal engineer planning safe changes."
    narrative = llm.complete(system=system, user=state.get("user_message", ""))

    files = state.get("relevant_files", [])
    plan = {
        "summary": narrative[:2000],
        "impacted_areas": files[:10],
        "implementation_steps": [
            "Identify impacted modules and contracts",
            "Implement change behind feature flag if needed",
            "Add or update automated tests",
            "Update documentation and operational runbooks",
        ],
        "tests_needed": ["unit_test", "integration_test"],
        "documentation_needed": ["api/docs", "changelog"],
        "release_impact": "minor",
        "risks": ["CSV injection", "RBAC gaps", "performance on large exports"],
        "rollback": ["Disable endpoint via feature flag", "Revert deployment artifact"],
    }

    msg = state.get("user_message", "").lower()
    if "csv" in msg and "downtime" in msg:
        plan["implementation_steps"] = [
            "Add GET /reports/downtime/export endpoint",
            "Reuse downtime aggregation service",
            "Add CSV formatter or reuse backend/common/exporters/csv_exporter.py",
            "Add CSV injection protection and row limits",
            "Add RBAC for admin and fleet_manager roles",
            "Add frontend export button in DowntimeReport.tsx",
            "Add API and frontend integration tests",
            "Add audit logging for export events",
            "Update docs/api/reports.md and CHANGELOG.md",
        ]

    steps = state.get("trace_steps", []) + [{"step": "planning", "plan_keys": list(plan.keys())}]
    return {"plan": plan, "trace_steps": steps}

"""Assemble user-facing structured response."""

from __future__ import annotations

from typing import Any


def run(state: dict[str, Any]) -> dict[str, Any]:
    pr_note = "PR is simulated in local mock mode; with GITHUB_TOKEN, branch/PR creation would call GitHub APIs via tools."
    if state.get("governance_precheck", {}).get("blocked"):
        summary = "Governance precheck blocked this request."
    elif state.get("requires_human_approval"):
        summary = state.get("approval_reason") or "Human approval required before proceeding."
    elif not state.get("validation_results", {}).get("passed", True):
        summary = "Validation failed; see validation_results for details."
    elif state.get("security_results", {}).get("blocked"):
        summary = "Security review blocked merge/PR due to critical findings."
    else:
        summary = (
            f"Processed intent {state.get('intent')} with {len(state.get('selected_tools', []))} tools. {pr_note}"
        )

    response = {
        "intent": state.get("intent"),
        "secondary_intents": state.get("secondary_intents", []),
        "summary": summary,
        "plan": state.get("plan", {}),
        "governance": {
            "precheck": state.get("governance_precheck", {}),
            "postcheck": state.get("governance_postcheck", {}),
        },
        "selected_tools": state.get("selected_tools", []),
        "tool_results": state.get("tool_results", []),
        "validation": state.get("validation_results", {}),
        "security": state.get("security_results", {}),
        "release": state.get("release_results", {}),
        "documentation": state.get("documentation_results", {}),
        "relevant_files": state.get("relevant_files", []),
        "requires_human_approval": state.get("requires_human_approval", False),
        "approval_reason": state.get("approval_reason"),
        "next_actions": [
            "Review proposed plan with engineering lead",
            "Ensure CI workflows are green before merging",
        ],
    }
    steps = state.get("trace_steps", []) + [{"step": "final_response"}]
    return {"final_response": response, "trace_steps": steps}

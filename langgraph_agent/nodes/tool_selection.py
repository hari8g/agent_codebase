"""Select tools and detect approval requirements."""

from __future__ import annotations

from typing import Any

from tool_registry.permissions import approval_always_required
from tool_registry.registry import get_default_registry


def _tools_for_task(state: dict[str, Any]) -> list[str]:
    intent = state.get("intent")
    secondary = set(state.get("secondary_intents", []))
    cls = state.get("task_classification")
    tools: list[str] = []

    if cls == "explanation_only":
        return ["search_codebase", "read_file", "scan_repository"]

    if intent == "governance_review":
        return ["scan_repository", "run_security_scan", "post_pr_comment"]

    if cls == "code_change" or intent == "new_feature_request":
        tools.extend(
            [
                "search_codebase",
                "read_file",
                "create_branch",
                "propose_patch",
                "run_tests",
                "run_security_scan",
                "open_pull_request",
            ]
        )
    if "release_prepare" in secondary or intent == "release_prepare":
        tools.extend(["update_changelog", "generate_release_notes", "create_release_candidate"])
    if intent == "documentation_update" or cls == "documentation":
        tools.append("update_documentation")

    if not tools:
        tools = ["search_codebase", "read_file"]

    # Preserve order unique
    seen: set[str] = set()
    ordered: list[str] = []
    for t in tools:
        if t not in seen:
            ordered.append(t)
            seen.add(t)
    return ordered


def run(state: dict[str, Any]) -> dict[str, Any]:
    registry = get_default_registry()
    role = state.get("user_context", {}).get("role", "viewer")
    selected = _tools_for_task(state)
    filtered: list[str] = []
    requires = False
    reason = None
    for name in selected:
        tool = next((t for t in registry.list_tools() if t.name == name), None)
        if not tool:
            continue
        from tool_registry.permissions import can_use_tool

        if not can_use_tool(role, tool):
            continue
        filtered.append(name)
        if tool.approval_required or approval_always_required(name):
            if name not in set(state.get("human_approvals", [])):
                requires = True
                reason = f"Tool {name} requires explicit human approval"

    if "deploy_to_production" in selected:
        requires = True
        reason = "Production deploy is approval-gated"

    steps = state.get("trace_steps", []) + [{"step": "tool_selection", "tools": filtered, "approval": requires}]
    return {
        "selected_tools": filtered,
        "requires_human_approval": requires,
        "approval_reason": reason,
        "trace_steps": steps,
    }

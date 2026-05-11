"""Execute selected tools via the governed registry."""

from __future__ import annotations

import os
from typing import Any

from observability.langfuse_client import get_trace_client
from tool_registry.registry import get_default_registry
from tool_registry.schemas import ToolInvocation


def _default_args(tool: str) -> dict[str, Any]:
    defaults: dict[str, dict[str, Any]] = {
        "search_codebase": {"query": "downtime export"},
        "read_file": {"path": "backend/reports/routes.py"},
        "scan_repository": {"path": "."},
        "create_branch": {"branch_name": "feature/downtime-csv-export"},
        "propose_patch": {"files": ["backend/reports/routes.py"], "diff": "mock diff"},
        "apply_patch": {"files": ["backend/reports/routes.py"], "diff": "mock diff"},
        "commit_changes": {"message": "feat: add downtime CSV export"},
        "open_pull_request": {"title": "Downtime CSV export", "head": "feature/downtime-csv-export", "base": "main"},
        "run_tests": {"suite": "unit"},
        "run_lint": {},
        "run_security_scan": {"severity_threshold": "medium"},
        "run_dependency_scan": {},
        "update_changelog": {"version": "1.4.0", "entry": "Add downtime CSV export"},
        "generate_release_notes": {"from_ref": "v1.3.0", "to_ref": "HEAD"},
        "create_release_candidate": {"version": "1.4.0-rc1"},
        "deploy_to_staging": {"version": "1.4.0-rc1"},
        "deploy_to_production": {"version": "1.4.0"},
        "rollback_release": {"version": "1.3.0"},
        "update_documentation": {"pages": ["docs/api/reports.md"]},
        "create_architecture_decision_record": {"title": "CSV export approach"},
        "post_pr_comment": {"pr_number": 4242, "body": "Governance checks scheduled."},
    }
    return defaults.get(tool, {})


def run(state: dict[str, Any]) -> dict[str, Any]:
    registry = get_default_registry()
    user = state.get("user_context", {})
    results: list[dict[str, Any]] = []
    trace = get_trace_client()
    for tool in state.get("selected_tools", []):
        invocation = ToolInvocation(name=tool, arguments=_default_args(tool))
        res = registry.invoke(
            invocation,
            user_id=user.get("user_id", ""),
            user_role=user.get("role", "viewer"),
            user_permissions=user.get("permissions", []),
            repo=state.get("repo", ""),
            session_id=state.get("session_id", ""),
            human_approvals=set(state.get("human_approvals", [])),
        )
        results.append(res.model_dump())
        trace.trace_tool_call(
            state.get("trace_id", ""),
            session_id=state.get("session_id", ""),
            user_id=user.get("user_id", ""),
            repo=state.get("repo", ""),
            tool_name=tool,
            input_summary=str(invocation.arguments)[:500],
            output_summary=str(res.data)[:500],
            latency_ms=float(res.data.get("latency_ms", 0)) if isinstance(res.data, dict) else 0.0,
            error=res.error,
        )

    steps = state.get("trace_steps", []) + [{"step": "code_execution", "tools": len(results)}]
    return {"tool_results": results, "trace_steps": steps}

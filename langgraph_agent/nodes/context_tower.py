"""Build the Context Tower from identity, memory, and policies."""

from __future__ import annotations

from typing import Any

from langgraph_agent.memory.governance_memory import GovernanceMemory
from langgraph_agent.schemas import (
    ArchitectureContext,
    CodebaseContextLayer,
    ContextTower,
    GovernanceContextLayer,
    HistoricalMemoryContext,
    RuntimeContext,
    SessionContext,
    TaskContext,
    UserIdentityContext,
)


def run(state: dict[str, Any]) -> dict[str, Any]:
    user = state.get("user_context", {})
    gm = GovernanceMemory()
    code = gm.load_code_policy().get("code_governance", {})
    sec = gm.load_security_policy().get("security_policy", {})
    rel = gm.load_release_policy().get("release_policy", {})

    stm = state.get("memory_results", {}).get("short_term", {})
    meta = stm.get("metadata", {})

    l1 = UserIdentityContext(
        user_id=user.get("user_id", ""),
        email=user.get("email", ""),
        role=user.get("role", "viewer"),
        permissions=user.get("permissions", []),
        tenant_id=user.get("tenant_id"),
        project_access=user.get("project_access", []),
    )
    l2 = SessionContext(
        session_id=state.get("session_id", ""),
        current_repo=state.get("repo", ""),
        active_branch=state.get("branch"),
        current_topic=meta.get("topic"),
        last_files_discussed=meta.get("last_files", []) or state.get("relevant_files", [])[:5],
        pending_approvals=meta.get("pending_approvals", []),
    )
    l3 = TaskContext(
        intent=state.get("intent", "unknown"),
        confidence=float(state.get("confidence", 0.0)),
        task_type=state.get("task_classification"),
        risk_level=state.get("risk_level", "low"),
        user_objective=state.get("user_message", "")[:2000],
    )
    hits = state.get("memory_results", {}).get("codebase_hits", []) or []
    hit_paths = [h.get("path") for h in hits if isinstance(h, dict) and h.get("path")]
    l4 = CodebaseContextLayer(
        relevant_files=state.get("relevant_files", []) or hit_paths,
        apis=[],
    )
    l5 = ArchitectureContext(
        approved_patterns=code.get("architecture_rules", []),
        forbidden_patterns=code.get("forbidden_patterns", []),
    )
    l6 = GovernanceContextLayer(
        code_governance_rules=code.get("forbidden_patterns", []),
        security_rules=sec.get("forbidden", []),
        release_rules=list(rel.get("gates", {}).keys()),
        tool_permission_rules=["agents_must_call_tool_registry"],
    )
    l7 = HistoricalMemoryContext(
        known_coding_patterns=[f.get("content", "") for f in state.get("memory_results", {}).get("long_term", [])][:5]
    )
    rel_snap = state.get("memory_results", {}).get("release_snapshot", {})
    l8 = RuntimeContext(
        release_candidate=str(rel_snap.get("version", "")),
        ci_status="unknown (local)",
        deployment_state=str(rel_snap.get("status", "")),
    )

    tower = ContextTower(
        l1_user=l1,
        l2_session=l2,
        l3_task=l3,
        l4_codebase=l4,
        l5_architecture=l5,
        l6_governance=l6,
        l7_historical=l7,
        l8_runtime=l8,
    )
    steps = state.get("trace_steps", []) + [{"step": "context_tower", "layers": list(ContextTower.model_fields)}]
    return {"context_tower": tower.model_dump(), "trace_steps": steps}

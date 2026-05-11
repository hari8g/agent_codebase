"""LangGraph agent state definition."""

from __future__ import annotations

from typing import Any, TypedDict

from langgraph_agent.schemas import ContextTower, MemoryRoutingDecision


class AgentState(TypedDict, total=False):
    """Mutable agent state passed between graph nodes."""

    request_id: str
    session_id: str
    user_message: str
    user_context: dict[str, Any]
    repo: str
    branch: str
    intent: str
    secondary_intents: list[str]
    confidence: float
    risk_level: str
    context_tower: dict[str, Any] | ContextTower
    memory_routing: dict[str, Any] | MemoryRoutingDecision
    memory_results: dict[str, Any]
    relevant_files: list[str]
    plan: dict[str, Any]
    governance_precheck: dict[str, Any]
    governance_postcheck: dict[str, Any]
    selected_tools: list[str]
    tool_results: list[dict[str, Any]]
    validation_results: dict[str, Any]
    security_results: dict[str, Any]
    release_results: dict[str, Any]
    documentation_results: dict[str, Any]
    task_classification: str
    skip_code_execution: bool
    skip_release: bool
    final_response: dict[str, Any]
    errors: list[str]
    trace_id: str
    requires_human_approval: bool
    approval_reason: str | None
    human_approvals: list[str]
    trace_steps: list[dict[str, Any]]
    indexer_manifest: dict[str, Any] | None

"""LangGraph definition with conditional routing and sequential fallback."""

from __future__ import annotations

import os
import uuid
from typing import Any

from langgraph_agent.state import AgentState

try:
    from langgraph.graph import END, START, StateGraph
except ImportError:  # pragma: no cover
    StateGraph = None  # type: ignore
    START = "__start__"
    END = "__end__"


def _wrap(fn):
    """Return only node deltas; LangGraph merges into ``AgentState`` channels."""

    def inner(state: AgentState) -> dict[str, Any]:
        return fn(dict(state))

    return inner


def _route_after_precheck(state: AgentState) -> str:
    if state.get("governance_precheck", {}).get("blocked"):
        return "blocked"
    return "continue"


def _route_after_tools(state: AgentState) -> str:
    if state.get("requires_human_approval"):
        return "approval"
    if state.get("skip_code_execution"):
        return "skip_exec"
    return "run"


def _route_after_validation(state: AgentState) -> str:
    if not state.get("validation_results", {}).get("passed", True):
        return "fail"
    return "ok"


def _route_after_security(state: AgentState) -> str:
    if state.get("security_results", {}).get("blocked"):
        return "block"
    return "ok"


def build_graph():
    """Compile the LangGraph graph."""

    from langgraph_agent.nodes import (
        codebase_retrieval,
        code_execution,
        context_tower,
        documentation,
        final_response,
        governance_postcheck,
        governance_precheck,
        identity_context,
        intent_recognition,
        memory_router_node,
        memory_update,
        planning,
        release,
        security_review,
        task_classifier,
        tool_selection,
        validation,
    )

    if StateGraph is None:
        raise RuntimeError("langgraph is not installed")

    graph = StateGraph(AgentState)
    graph.add_node("identity_context", _wrap(identity_context.run))
    graph.add_node("intent_recognition", _wrap(intent_recognition.run))
    graph.add_node("memory_router", _wrap(memory_router_node.run))
    graph.add_node("context_tower", _wrap(context_tower.run))
    graph.add_node("codebase_retrieval", _wrap(codebase_retrieval.run))
    graph.add_node("task_classifier", _wrap(task_classifier.run))
    graph.add_node("planning", _wrap(planning.run))
    graph.add_node("governance_precheck", _wrap(governance_precheck.run))
    graph.add_node("tool_selection", _wrap(tool_selection.run))
    graph.add_node("code_execution", _wrap(code_execution.run))
    graph.add_node("validation", _wrap(validation.run))
    graph.add_node("security_review", _wrap(security_review.run))
    graph.add_node("release", _wrap(release.run))
    graph.add_node("documentation", _wrap(documentation.run))
    graph.add_node("governance_postcheck", _wrap(governance_postcheck.run))
    graph.add_node("memory_update", _wrap(memory_update.run))
    graph.add_node("final_response", _wrap(final_response.run))

    graph.add_edge(START, "identity_context")
    graph.add_edge("identity_context", "intent_recognition")
    graph.add_edge("intent_recognition", "memory_router")
    graph.add_edge("memory_router", "context_tower")
    graph.add_edge("context_tower", "codebase_retrieval")
    graph.add_edge("codebase_retrieval", "task_classifier")
    graph.add_edge("task_classifier", "planning")
    graph.add_edge("planning", "governance_precheck")

    graph.add_conditional_edges(
        "governance_precheck",
        _route_after_precheck,
        {"blocked": "final_response", "continue": "tool_selection"},
    )

    graph.add_conditional_edges(
        "tool_selection",
        _route_after_tools,
        {"approval": "final_response", "skip_exec": "validation", "run": "code_execution"},
    )

    graph.add_edge("code_execution", "validation")

    graph.add_conditional_edges(
        "validation",
        _route_after_validation,
        {"fail": "memory_update", "ok": "security_review"},
    )

    graph.add_conditional_edges(
        "security_review",
        _route_after_security,
        {"block": "memory_update", "ok": "release"},
    )

    graph.add_edge("release", "documentation")
    graph.add_edge("documentation", "governance_postcheck")
    graph.add_edge("governance_postcheck", "memory_update")
    graph.add_edge("memory_update", "final_response")
    graph.add_edge("final_response", END)

    return graph.compile()


def _sequential_run(initial: dict[str, Any]) -> dict[str, Any]:
    """Fallback executor mirroring graph semantics if compilation fails."""

    from langgraph_agent.nodes import (
        codebase_retrieval,
        code_execution,
        context_tower,
        documentation,
        final_response,
        governance_postcheck,
        governance_precheck,
        identity_context,
        intent_recognition,
        memory_router_node,
        memory_update,
        planning,
        release,
        security_review,
        task_classifier,
        tool_selection,
        validation,
    )

    state = dict(initial)
    steps_chain = [
        identity_context.run,
        intent_recognition.run,
        memory_router_node.run,
        context_tower.run,
        codebase_retrieval.run,
        task_classifier.run,
        planning.run,
        governance_precheck.run,
    ]
    for fn in steps_chain:
        state.update(fn(state))
    if state.get("governance_precheck", {}).get("blocked"):
        state.update(final_response.run(state))
        return state
    state.update(tool_selection.run(state))
    if state.get("requires_human_approval"):
        state.update(final_response.run(state))
        return state
    if not state.get("skip_code_execution"):
        state.update(code_execution.run(state))
    state.update(validation.run(state))
    if not state.get("validation_results", {}).get("passed", True):
        state.update(memory_update.run(state))
        state.update(final_response.run(state))
        return state
    state.update(security_review.run(state))
    if state.get("security_results", {}).get("blocked"):
        state.update(memory_update.run(state))
        state.update(final_response.run(state))
        return state
    state.update(release.run(state))
    state.update(documentation.run(state))
    state.update(governance_postcheck.run(state))
    state.update(memory_update.run(state))
    state.update(final_response.run(state))
    return state


def run_agent_graph(initial: dict[str, Any]) -> dict[str, Any]:
    """Execute the engineering agent graph."""

    payload = dict(initial)
    payload.setdefault("request_id", str(uuid.uuid4()))
    payload.setdefault("trace_id", str(uuid.uuid4()))
    payload.setdefault("human_approvals", [])
    payload.setdefault("errors", [])

    try:
        app = build_graph()
        return app.invoke(payload)
    except Exception:
        return _sequential_run(payload)

"""Fetch memory slices based on routing decision."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from observability.langfuse_client import get_trace_client
from langgraph_agent.memory.codebase_memory import CodebaseMemory
from langgraph_agent.memory.governance_memory import GovernanceMemory
from langgraph_agent.memory.long_term import LongTermMemory
from langgraph_agent.memory.memory_router import MemoryRouter
from langgraph_agent.memory.release_memory import ReleaseMemory
from langgraph_agent.memory.short_term import ShortTermMemory

_REPO_ROOT = Path(__file__).resolve().parents[2]


def run(state: dict[str, Any]) -> dict[str, Any]:
    router = MemoryRouter()
    decision = router.route(intent=state.get("intent", "unknown"), message=state.get("user_message", ""))
    mem: dict[str, Any] = {"routing": decision.model_dump()}
    trace = get_trace_client()
    session_id = state.get("session_id", "")
    user = state.get("user_context", {})
    repo = state.get("repo", "")

    if decision.use_short_term:
        stm = ShortTermMemory()
        mem["short_term"] = {
            "recent_messages": stm.get_recent_messages(session_id, limit=5),
            "metadata": stm.get_session(session_id).get("metadata", {}),
        }
        trace.trace_memory_retrieval(
            state.get("trace_id", ""),
            session_id=session_id,
            user_id=user.get("user_id", ""),
            repo=repo,
            memory_type="short_term",
            query=state.get("user_message", "")[:200],
            hits=len(mem["short_term"]["recent_messages"]),
            latency_ms=0.2,
        )
    if decision.use_long_term:
        ltm = LongTermMemory()
        mem["long_term"] = ltm.search_project_memory(repo, state.get("user_message", ""))
        trace.trace_memory_retrieval(
            state.get("trace_id", ""),
            session_id=session_id,
            user_id=user.get("user_id", ""),
            repo=repo,
            memory_type="long_term",
            query=state.get("user_message", "")[:200],
            hits=len(mem["long_term"]),
            latency_ms=0.2,
        )
    if decision.use_codebase:
        cm = CodebaseMemory()
        mem["codebase_hits"] = cm.search(repo, state.get("user_message", ""))
        trace.trace_memory_retrieval(
            state.get("trace_id", ""),
            session_id=session_id,
            user_id=user.get("user_id", ""),
            repo=repo,
            memory_type="codebase",
            query=state.get("user_message", "")[:200],
            hits=len(mem.get("codebase_hits", [])),
            latency_ms=0.2,
        )
    if decision.use_governance:
        gm = GovernanceMemory()
        mem["governance_snippets"] = gm.get_relevant_rules(state.get("intent", "unknown"))
    if decision.use_release:
        rm = ReleaseMemory()
        mem["release_snapshot"] = rm.get_current_release(repo)

    steps = state.get("trace_steps", []) + [{"step": "memory_router", "routing": decision.model_dump()}]
    return {"memory_routing": decision.model_dump(), "memory_results": mem, "trace_steps": steps}

"""Persist session updates and durable learnings (no secrets)."""

from __future__ import annotations

from typing import Any

from langgraph_agent.memory.long_term import LongTermMemory
from langgraph_agent.memory.short_term import ShortTermMemory


def run(state: dict[str, Any]) -> dict[str, Any]:
    stm = ShortTermMemory()
    session_id = state.get("session_id", "")
    stm.append_message(
        session_id,
        "user",
        (state.get("user_message") or "")[:4000],
    )
    stm.update_session(
        session_id,
        {
            "topic": state.get("intent"),
            "last_files": state.get("relevant_files", [])[:5],
        },
    )

    ltm = LongTermMemory()
    if state.get("intent") == "new_feature_request":
        ltm.add_project_fact(
            state.get("repo", ""),
            "pattern",
            "CSV exports must include RBAC, row limits, injection protection, audit logs.",
            {"intent": state.get("intent")},
        )

    steps = state.get("trace_steps", []) + [{"step": "memory_update"}]
    return {"trace_steps": steps}

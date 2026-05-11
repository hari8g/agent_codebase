"""Summarize validation outcomes from tool results."""

from __future__ import annotations

from typing import Any


def run(state: dict[str, Any]) -> dict[str, Any]:
    passed = True
    messages: list[str] = []
    for tr in state.get("tool_results", []):
        if tr.get("tool") in {"run_tests", "run_lint"}:
            data = tr.get("data") or {}
            if data.get("passed") is False:
                passed = False
                messages.append(f"{tr.get('tool')} failed")
        if tr.get("error"):
            passed = False
            messages.append(tr["error"])

    summary = {"passed": passed, "messages": messages or ["validation skipped or clean (mock)"]}
    steps = state.get("trace_steps", []) + [{"step": "validation", **summary}]
    return {"validation_results": summary, "trace_steps": steps}

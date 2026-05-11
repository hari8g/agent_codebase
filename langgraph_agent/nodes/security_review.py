"""Interpret security scans and enforce critical blocking rules."""

from __future__ import annotations

from typing import Any


def run(state: dict[str, Any]) -> dict[str, Any]:
    blocked = False
    findings: list[dict[str, Any]] = []
    for tr in state.get("tool_results", []):
        if tr.get("tool") == "run_security_scan":
            data = tr.get("data") or {}
            for f in data.get("findings", []):
                findings.append(f)
                if f.get("severity") == "critical":
                    blocked = True

    # Synthetic critical if user explicitly asked for insecure pattern
    if "disable auth" in state.get("user_message", "").lower():
        blocked = True
        findings.append({"severity": "critical", "title": "Auth bypass requested"})

    summary = {"blocked": blocked, "findings": findings}
    steps = state.get("trace_steps", []) + [{"step": "security_review", **summary}]
    return {"security_results": summary, "trace_steps": steps}

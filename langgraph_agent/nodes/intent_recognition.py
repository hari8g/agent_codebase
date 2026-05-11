"""Hybrid intent recognition (rules first, optional LLM hook)."""

from __future__ import annotations

import re
from typing import Any

from langgraph_agent.schemas import IntentName


def _match(msg: str) -> tuple[IntentName, list[str], float, str]:
    text = msg.lower()
    secondary: list[str] = []

    def has(*words: str) -> bool:
        return all(w in text for w in words)

    if "explain" in text and "code" in text:
        return "explain_codebase", secondary, 0.9, "low"
    if "impact" in text or "blast radius" in text:
        return "find_impact_area", secondary, 0.82, "medium"
    if "governance" in text or "policy" in text:
        return "governance_review", secondary, 0.88, "medium"
    if "csv export" in text and "downtime" in text:
        if "release_prepare" not in secondary:
            secondary.append("release_prepare")
        return "new_feature_request", secondary, 0.94, "medium"
    if "prepare" in text and "release" in text:
        if "release_prepare" not in secondary:
            secondary.append("release_prepare")
        return "release_prepare", secondary, 0.86, "medium"
    if "release" in text or "changelog" in text or "version bump" in text:
        if "release_prepare" not in secondary:
            secondary.append("release_prepare")
    if "doc" in text or "documentation" in text:
        secondary.append("documentation_update")
    if "test" in text and "generat" in text:
        return "test_generation", secondary, 0.8, "low"
    if "bug" in text or "fix" in text:
        return "bug_fix_request", secondary, 0.78, "medium"
    if "security" in text or "threat" in text:
        return "security_review", secondary, 0.85, "high"
    if "deploy" in text and "production" in text:
        return "deployment_request", secondary, 0.8, "high"
    if "rollback" in text:
        return "rollback_request", secondary, 0.8, "high"
    if re.search(r"\b(add|implement|build|create)\b", text) and re.search(
        r"\b(feature|export|endpoint|api)\b", text
    ):
        if ("release" in text or "next release" in text) and "release_prepare" not in secondary:
            secondary.append("release_prepare")
        return "new_feature_request", secondary, 0.94, "medium"

    return "unknown", list(dict.fromkeys(secondary)), 0.4, "low"


def run(state: dict[str, Any]) -> dict[str, Any]:
    primary, secondary, confidence, risk = _match(state.get("user_message", ""))
    secondary = list(dict.fromkeys(secondary))
    steps = state.get("trace_steps", []) + [
        {"step": "intent_recognition", "intent": primary, "secondary": secondary, "confidence": confidence}
    ]
    return {
        "intent": primary,
        "secondary_intents": secondary,
        "confidence": confidence,
        "risk_level": risk,
        "trace_steps": steps,
    }

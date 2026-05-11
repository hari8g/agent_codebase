"""Classify work type for routing and tool planning."""

from __future__ import annotations

from typing import Any


def run(state: dict[str, Any]) -> dict[str, Any]:
    intent = state.get("intent", "unknown")
    if intent == "explain_codebase":
        classification = "explanation_only"
        skip_code = True
        skip_release = True
    elif intent == "governance_review":
        classification = "governance_review"
        skip_code = True
        skip_release = True
    elif intent == "release_prepare" or "release_prepare" in state.get("secondary_intents", []):
        classification = "release_management"
        skip_code = True
        skip_release = False
    elif intent in ("new_feature_request", "bug_fix_request"):
        classification = "code_change"
        skip_code = False
        skip_release = False
    elif intent == "documentation_update":
        classification = "documentation"
        skip_code = True
        skip_release = True
    elif intent in ("deployment_request", "rollback_request"):
        classification = "deployment"
        skip_code = True
        skip_release = False
    else:
        classification = "planning_only"
        skip_code = intent == "unknown"
        skip_release = True

    steps = state.get("trace_steps", []) + [{"step": "task_classifier", "classification": classification}]
    return {
        "task_classification": classification,
        "skip_code_execution": skip_code,
        "skip_release": skip_release,
        "trace_steps": steps,
    }

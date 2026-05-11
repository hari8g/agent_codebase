"""Intent recognition tests."""

from __future__ import annotations

from langgraph_agent.nodes import intent_recognition


def test_feature_request_and_release_secondary():
    msg = "Add CSV export to the downtime report and prepare it for next release."
    out = intent_recognition.run({"user_message": msg, "trace_steps": []})
    assert out["intent"] == "new_feature_request"
    assert "release_prepare" in out["secondary_intents"]


def test_release_request():
    out = intent_recognition.run({"user_message": "Prepare next release with changelog", "trace_steps": []})
    assert out["intent"] == "release_prepare"


def test_governance_review():
    out = intent_recognition.run({"user_message": "Review this PR for governance policies", "trace_steps": []})
    assert out["intent"] == "governance_review"


def test_unknown():
    out = intent_recognition.run({"user_message": "asdf qwer zxcv", "trace_steps": []})
    assert out["intent"] == "unknown"

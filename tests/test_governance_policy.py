"""Governance policy tests."""

from __future__ import annotations

from langgraph_agent.governance_policy import (
    csv_export_required_controls,
    governance_precheck_summary,
    plan_covers_csv_export_controls,
)


def test_csv_export_controls():
    plan = " ".join(
        [
            "rbac",
            "row limit",
            "csv injection protection",
            "audit log",
            "integration test",
        ]
    )
    assert plan_covers_csv_export_controls(plan)["ok"] is True
    assert "rbac_check" in csv_export_required_controls()


def test_direct_push_to_main_blocked():
    plan = "We will direct push to main without review"
    summary = governance_precheck_summary(plan, intent="new_feature_request")
    assert summary["allowed"] is False


def test_hardcoded_secret_blocked():
    plan = "Set api_key=sk-123 in the client for testing"
    summary = governance_precheck_summary(plan, intent="new_feature_request")
    assert summary["allowed"] is False

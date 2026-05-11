"""Graph routing smoke tests."""

from __future__ import annotations

from langgraph_agent.graph import run_agent_graph


def test_explain_skips_mutating_tools():
    result = run_agent_graph(
        {
            "session_id": "s1",
            "user_message": "Explain this codebase architecture",
            "repo": "demo",
            "user_context": {},
        }
    )
    assert result.get("intent") == "explain_codebase"
    tools = result.get("selected_tools", [])
    assert "create_branch" not in tools


def test_feature_request_runs_planning_and_governance():
    result = run_agent_graph(
        {
            "session_id": "s2",
            "user_message": "Add a new feature to retry failed payment webhooks",
            "repo": "demo",
            "user_context": {},
        }
    )
    assert result.get("intent") == "new_feature_request"
    assert result.get("plan")
    assert result.get("governance_precheck")


def test_release_prepare_hits_release_node():
    result = run_agent_graph(
        {
            "session_id": "s3",
            "user_message": "Prepare next release with changelog and notes",
            "repo": "demo",
            "user_context": {},
        }
    )
    assert result.get("release_results") is not None

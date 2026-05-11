"""Memory router tests."""

from __future__ import annotations

from langgraph_agent.memory.memory_router import MemoryRouter


def test_follow_up_uses_short_term():
    router = MemoryRouter()
    decision = router.route(intent="new_feature_request", message="Use the same export logic as before")
    assert decision.use_short_term is True


def test_architecture_query_uses_long_term():
    router = MemoryRouter()
    decision = router.route(intent="explain_codebase", message="Explain architecture boundaries")
    assert decision.use_long_term is True


def test_feature_request_uses_codebase_and_governance():
    router = MemoryRouter()
    decision = router.route(intent="new_feature_request", message="Add a new REST endpoint for invoices")
    assert decision.use_codebase is True
    assert decision.use_governance is True

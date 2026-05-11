"""Routes memory fetches based on intent and utterance heuristics."""

from __future__ import annotations

from langgraph_agent.schemas import MemoryRoutingDecision


class MemoryRouter:
    """Decides which memory stores should participate in a turn."""

    def route(self, *, intent: str, message: str) -> MemoryRoutingDecision:
        text = message.lower()
        follow = any(
            kw in text for kw in ("same", "that", "previous", "earlier", "above", "it", "this change")
        )

        use_short = True
        use_long = False
        use_codebase = False
        use_governance = False
        use_release = False
        rationale_parts: list[str] = []

        if follow:
            rationale_parts.append("Follow-up phrasing detected → short-term memory.")
        if intent in ("explain_codebase", "find_impact_area", "governance_review"):
            use_long = True
            rationale_parts.append("Explanation/impact/governance → long-term patterns.")
        if intent in (
            "new_feature_request",
            "bug_fix_request",
            "test_generation",
            "find_impact_area",
            "documentation_update",
        ):
            use_codebase = True
            rationale_parts.append("Code change or navigation → codebase memory.")
        if intent in ("governance_review", "new_feature_request", "security_review", "release_prepare"):
            use_governance = True
            rationale_parts.append("Governance-sensitive → policy memory.")
        if intent == "release_prepare" or "release" in text:
            use_release = True
            rationale_parts.append("Release language → release memory.")

        return MemoryRoutingDecision(
            use_short_term=use_short,
            use_long_term=use_long,
            use_codebase=use_codebase,
            use_governance=use_governance,
            use_release=use_release,
            rationale=" ".join(rationale_parts) or "Default routing with session context.",
        )

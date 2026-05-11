"""Structured models including the Context Tower (L1–L8)."""

from __future__ import annotations

from typing import Any, Literal

from pydantic import BaseModel, Field

IntentName = Literal[
    "explain_codebase",
    "find_impact_area",
    "new_feature_request",
    "bug_fix_request",
    "test_generation",
    "security_review",
    "release_prepare",
    "governance_review",
    "documentation_update",
    "deployment_request",
    "rollback_request",
    "unknown",
]


class UserIdentityContext(BaseModel):
    """L1: User identity context."""

    user_id: str
    email: str
    role: str
    permissions: list[str] = Field(default_factory=list)
    tenant_id: str | None = None
    project_access: list[str] = Field(default_factory=list)


class SessionContext(BaseModel):
    """L2: Session context."""

    session_id: str
    current_repo: str
    active_branch: str | None = None
    active_pr: str | None = None
    current_topic: str | None = None
    last_files_discussed: list[str] = Field(default_factory=list)
    pending_approvals: list[str] = Field(default_factory=list)


class TaskContext(BaseModel):
    """L3: Task context."""

    intent: IntentName | str
    confidence: float = 0.0
    task_type: str | None = None
    risk_level: str = "low"
    user_objective: str = ""


class CodebaseContextLayer(BaseModel):
    """L4: Codebase context."""

    relevant_files: list[str] = Field(default_factory=list)
    apis: list[str] = Field(default_factory=list)
    functions: list[str] = Field(default_factory=list)
    tests: list[str] = Field(default_factory=list)
    modules: list[str] = Field(default_factory=list)
    dependencies: list[str] = Field(default_factory=list)


class ArchitectureContext(BaseModel):
    """L5: Architecture context."""

    service_boundaries: list[str] = Field(default_factory=list)
    approved_patterns: list[str] = Field(default_factory=list)
    forbidden_patterns: list[str] = Field(default_factory=list)
    adr_summaries: list[str] = Field(default_factory=list)
    ownership_rules: list[str] = Field(default_factory=list)


class GovernanceContextLayer(BaseModel):
    """L6: Governance context."""

    code_governance_rules: list[str] = Field(default_factory=list)
    security_rules: list[str] = Field(default_factory=list)
    release_rules: list[str] = Field(default_factory=list)
    tool_permission_rules: list[str] = Field(default_factory=list)


class HistoricalMemoryContext(BaseModel):
    """L7: Historical memory."""

    past_prs: list[str] = Field(default_factory=list)
    past_incidents: list[str] = Field(default_factory=list)
    recurring_failures: list[str] = Field(default_factory=list)
    release_learnings: list[str] = Field(default_factory=list)
    known_coding_patterns: list[str] = Field(default_factory=list)


class RuntimeContext(BaseModel):
    """L8: Runtime / delivery context."""

    ci_status: str | None = None
    release_candidate: str | None = None
    deployment_state: str | None = None
    open_issues: list[str] = Field(default_factory=list)
    environment_status: str | None = None


class ContextTower(BaseModel):
    """Layered context for each agent turn."""

    l1_user: UserIdentityContext
    l2_session: SessionContext
    l3_task: TaskContext
    l4_codebase: CodebaseContextLayer
    l5_architecture: ArchitectureContext
    l6_governance: GovernanceContextLayer
    l7_historical: HistoricalMemoryContext
    l8_runtime: RuntimeContext


class MemoryRoutingDecision(BaseModel):
    """Router output describing which stores to query."""

    use_short_term: bool = True
    use_long_term: bool = False
    use_codebase: bool = False
    use_governance: bool = False
    use_release: bool = False
    rationale: str = ""

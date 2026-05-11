"""Pydantic schemas for tool inputs and registry metadata."""

from __future__ import annotations

from typing import Any, Literal

from pydantic import BaseModel, Field


RiskLevel = Literal["low", "medium", "high", "critical"]


class ToolInvocation(BaseModel):
    """Normalized tool invocation request from the agent."""

    name: str
    arguments: dict[str, Any] = Field(default_factory=dict)


class ToolInvocationResult(BaseModel):
    """Result envelope returned to the agent."""

    ok: bool
    tool: str
    data: dict[str, Any] = Field(default_factory=dict)
    error: str | None = None
    audit_id: str | None = None


class ToolDefinition(BaseModel):
    """Registry entry describing a governed tool."""

    name: str
    description: str
    input_schema: dict[str, Any]
    output_schema: dict[str, Any]
    risk_level: RiskLevel
    required_permissions: list[str]
    approval_required: bool
    enabled: bool = True


class ToolCallAuditRecord(BaseModel):
    """Persisted audit row for a tool call."""

    audit_id: str
    tool: str
    user_id: str
    role: str
    repo: str
    risk_level: RiskLevel
    arguments: dict[str, Any]
    result_ok: bool
    timestamp_iso: str

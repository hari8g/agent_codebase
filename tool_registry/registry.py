"""MCP-style tool registry: schema validation, risk, permissions, audit, dispatch."""

from __future__ import annotations

import json
import os
import time
import uuid
from dataclasses import dataclass
from typing import Any, Callable

from tool_registry import audit
from tool_registry.permissions import approval_always_required, can_use_tool, user_has_permissions
from tool_registry.schemas import RiskLevel, ToolDefinition, ToolInvocation, ToolInvocationResult
from tool_registry.tools import ci_tools, docs_tools, github_tools, release_tools, repo_scanner_tools, security_tools

Handler = Callable[[dict[str, Any], dict[str, Any]], dict[str, Any]]


def _schema(props: dict[str, Any], required: list[str] | None = None) -> dict[str, Any]:
    return {"type": "object", "properties": props, "required": required or []}


def _validate_args(args: dict[str, Any], schema: dict[str, Any]) -> None:
    for key in schema.get("required", []):
        if key not in args:
            raise ValueError(f"Missing required field '{key}' for tool input")


@dataclass
class RegisteredTool:
    definition: ToolDefinition
    handler: Handler


class ToolRegistry:
    """Central registry; agents must call only this layer (never GitHub/DB directly)."""

    def __init__(self, tools: dict[str, RegisteredTool] | None = None) -> None:
        self._tools = tools or _build_default_tools()

    def list_tools(self) -> list[ToolDefinition]:
        return [t.definition for t in self._tools.values() if t.definition.enabled]

    def get_tool_definition(self, name: str) -> ToolDefinition:
        """Return a tool definition for permission tests."""

        if name not in self._tools:
            raise KeyError(name)
        return self._tools[name].definition

    def invoke(
        self,
        invocation: ToolInvocation,
        *,
        user_id: str,
        user_role: str,
        user_permissions: list[str],
        repo: str,
        session_id: str,
        human_approvals: set[str] | None = None,
    ) -> ToolInvocationResult:
        """Validate, authorize, audit, and execute a tool."""

        human_approvals = human_approvals or set()
        if invocation.name not in self._tools:
            return ToolInvocationResult(ok=False, tool=invocation.name, error="unknown_tool")

        reg = self._tools[invocation.name]
        tool = reg.definition
        if not tool.enabled:
            return ToolInvocationResult(ok=False, tool=tool.name, error="tool_disabled")

        try:
            _validate_args(invocation.arguments, tool.input_schema)
        except ValueError as exc:
            return ToolInvocationResult(ok=False, tool=tool.name, error=str(exc))

        if not can_use_tool(user_role, tool):
            return ToolInvocationResult(ok=False, tool=tool.name, error="permission_denied_role")

        if not user_has_permissions(user_permissions, tool.required_permissions):
            return ToolInvocationResult(ok=False, tool=tool.name, error="permission_denied_scopes")

        needs_approval = tool.approval_required or approval_always_required(tool.name)
        if needs_approval and invocation.name not in human_approvals:
            return ToolInvocationResult(
                ok=False,
                tool=tool.name,
                error="approval_required",
                data={"approval_token": str(uuid.uuid4())},
            )

        ctx = {
            "user_id": user_id,
            "role": user_role,
            "repo": repo,
            "session_id": session_id,
        }
        start = time.perf_counter()
        ok = True
        try:
            data = reg.handler(invocation.arguments, ctx)
        except Exception as exc:  # pragma: no cover - tool isolation
            ok = False
            data = {"error": str(exc)}
        latency_ms = (time.perf_counter() - start) * 1000
        data = {**data, "latency_ms": latency_ms}
        audit_id = audit.append_audit(
            tool=tool.name,
            user_id=user_id,
            role=user_role,
            repo=repo,
            risk_level=tool.risk_level,
            arguments=invocation.arguments,
            result_ok=ok and not data.get("error"),
        )
        return ToolInvocationResult(ok=ok, tool=tool.name, data=data, audit_id=audit_id)


_default_registry: ToolRegistry | None = None


def get_default_registry() -> ToolRegistry:
    global _default_registry
    if _default_registry is None:
        _default_registry = ToolRegistry()
    return _default_registry


def _T(
    name: str,
    description: str,
    *,
    input_schema: dict[str, Any],
    output_schema: dict[str, Any],
    risk_level: RiskLevel,
    required_permissions: list[str],
    approval_required: bool,
    handler: Handler,
) -> RegisteredTool:
    definition = ToolDefinition(
        name=name,
        description=description,
        input_schema=input_schema,
        output_schema=output_schema,
        risk_level=risk_level,
        required_permissions=required_permissions,
        approval_required=approval_required,
        enabled=True,
    )
    return RegisteredTool(definition=definition, handler=handler)


def _build_default_tools() -> dict[str, RegisteredTool]:
    low = _schema({"query": {"type": "string"}}, ["query"])
    path_schema = _schema({"path": {"type": "string"}}, ["path"])
    branch_schema = _schema({"branch_name": {"type": "string"}}, ["branch_name"])
    patch_schema = _schema({"files": {"type": "array"}, "diff": {"type": "string"}})
    pr_schema = _schema(
        {"title": {"type": "string"}, "body": {"type": "string"}, "head": {"type": "string"}, "base": {"type": "string"}},
        ["title", "head", "base"],
    )
    tests_schema = _schema({"suite": {"type": "string"}})
    changelog_schema = _schema({"version": {"type": "string"}, "entry": {"type": "string"}}, ["version", "entry"])
    deploy_schema = _schema({"version": {"type": "string"}})
    docs_schema = _schema({"pages": {"type": "array"}})
    adr_schema = _schema({"title": {"type": "string"}}, ["title"])
    comment_schema = _schema({"pr_number": {"type": "integer"}, "body": {"type": "string"}}, ["pr_number", "body"])
    commit_schema = _schema({"message": {"type": "string"}}, ["message"])
    destructive_schema = _schema({"reason": {"type": "string"}}, ["reason"])

    out_schema: dict[str, Any] = {"type": "object"}

    tools: dict[str, RegisteredTool] = {
        "search_codebase": _T(
            "search_codebase",
            "Search indexed codebase",
            input_schema=low,
            output_schema=out_schema,
            risk_level="low",
            required_permissions=["repo:read"],
            approval_required=False,
            handler=github_tools.search_codebase,
        ),
        "read_file": _T(
            "read_file",
            "Read a repository file",
            input_schema=path_schema,
            output_schema=out_schema,
            risk_level="low",
            required_permissions=["repo:read"],
            approval_required=False,
            handler=github_tools.read_file,
        ),
        "scan_repository": _T(
            "scan_repository",
            "Scan repository structure",
            input_schema=_schema({"path": {"type": "string"}}),
            output_schema=out_schema,
            risk_level="low",
            required_permissions=["repo:read"],
            approval_required=False,
            handler=repo_scanner_tools.scan_repository,
        ),
        "create_branch": _T(
            "create_branch",
            "Create a feature branch",
            input_schema=branch_schema,
            output_schema=out_schema,
            risk_level="medium",
            required_permissions=["repo:write"],
            approval_required=False,
            handler=github_tools.create_branch,
        ),
        "propose_patch": _T(
            "propose_patch",
            "Propose a patch diff",
            input_schema=patch_schema,
            output_schema=out_schema,
            risk_level="medium",
            required_permissions=["repo:write"],
            approval_required=False,
            handler=github_tools.propose_patch,
        ),
        "apply_patch": _T(
            "apply_patch",
            "Apply a patch to the working tree",
            input_schema=patch_schema,
            output_schema=out_schema,
            risk_level="high",
            required_permissions=["repo:write"],
            approval_required=False,
            handler=github_tools.apply_patch,
        ),
        "commit_changes": _T(
            "commit_changes",
            "Commit working tree changes",
            input_schema=commit_schema,
            output_schema=out_schema,
            risk_level="high",
            required_permissions=["repo:write"],
            approval_required=False,
            handler=github_tools.commit_changes,
        ),
        "open_pull_request": _T(
            "open_pull_request",
            "Open a pull request",
            input_schema=pr_schema,
            output_schema=out_schema,
            risk_level="medium",
            required_permissions=["pr:create"],
            approval_required=False,
            handler=github_tools.open_pull_request,
        ),
        "run_tests": _T(
            "run_tests",
            "Run automated tests",
            input_schema=tests_schema,
            output_schema=out_schema,
            risk_level="low",
            required_permissions=["ci:run"],
            approval_required=False,
            handler=ci_tools.run_tests,
        ),
        "run_lint": _T(
            "run_lint",
            "Run linter",
            input_schema=_schema({}),
            output_schema=out_schema,
            risk_level="low",
            required_permissions=["ci:run"],
            approval_required=False,
            handler=ci_tools.run_lint,
        ),
        "run_security_scan": _T(
            "run_security_scan",
            "Run static/application security scan",
            input_schema=_schema({"severity_threshold": {"type": "string"}}),
            output_schema=out_schema,
            risk_level="medium",
            required_permissions=["ci:run"],
            approval_required=False,
            handler=security_tools.run_security_scan,
        ),
        "run_dependency_scan": _T(
            "run_dependency_scan",
            "Scan dependencies for vulnerabilities",
            input_schema=_schema({}),
            output_schema=out_schema,
            risk_level="medium",
            required_permissions=["ci:run"],
            approval_required=False,
            handler=security_tools.run_dependency_scan,
        ),
        "update_changelog": _T(
            "update_changelog",
            "Update changelog for a version",
            input_schema=changelog_schema,
            output_schema=out_schema,
            risk_level="medium",
            required_permissions=["repo:write"],
            approval_required=False,
            handler=release_tools.update_changelog,
        ),
        "generate_release_notes": _T(
            "generate_release_notes",
            "Generate release notes",
            input_schema=_schema({"from_ref": {"type": "string"}, "to_ref": {"type": "string"}}),
            output_schema=out_schema,
            risk_level="medium",
            required_permissions=["repo:read"],
            approval_required=False,
            handler=release_tools.generate_release_notes,
        ),
        "create_release_candidate": _T(
            "create_release_candidate",
            "Create a release candidate artifact",
            input_schema=deploy_schema,
            output_schema=out_schema,
            risk_level="high",
            required_permissions=["release:create"],
            approval_required=False,
            handler=release_tools.create_release_candidate,
        ),
        "deploy_to_staging": _T(
            "deploy_to_staging",
            "Deploy to staging environment",
            input_schema=deploy_schema,
            output_schema=out_schema,
            risk_level="high",
            required_permissions=["deploy:staging"],
            approval_required=False,
            handler=release_tools.deploy_to_staging,
        ),
        "deploy_to_production": _T(
            "deploy_to_production",
            "Deploy to production (always approval-gated)",
            input_schema=deploy_schema,
            output_schema=out_schema,
            risk_level="critical",
            required_permissions=["deploy:production"],
            approval_required=True,
            handler=release_tools.deploy_to_production,
        ),
        "rollback_release": _T(
            "rollback_release",
            "Rollback a release",
            input_schema=deploy_schema,
            output_schema=out_schema,
            risk_level="critical",
            required_permissions=["deploy:production"],
            approval_required=True,
            handler=release_tools.rollback_release,
        ),
        "update_documentation": _T(
            "update_documentation",
            "Update documentation pages",
            input_schema=docs_schema,
            output_schema=out_schema,
            risk_level="medium",
            required_permissions=["docs:write"],
            approval_required=False,
            handler=docs_tools.update_documentation,
        ),
        "create_architecture_decision_record": _T(
            "create_architecture_decision_record",
            "Create an ADR",
            input_schema=adr_schema,
            output_schema=out_schema,
            risk_level="low",
            required_permissions=["docs:write"],
            approval_required=False,
            handler=docs_tools.create_architecture_decision_record,
        ),
        "post_pr_comment": _T(
            "post_pr_comment",
            "Post a PR comment",
            input_schema=comment_schema,
            output_schema=out_schema,
            risk_level="low",
            required_permissions=["pr:comment"],
            approval_required=False,
            handler=github_tools.post_pr_comment,
        ),
        "destructive_repo_operation": _T(
            "destructive_repo_operation",
            "Explicit destructive repository operation (always approval-gated)",
            input_schema=destructive_schema,
            output_schema=out_schema,
            risk_level="critical",
            required_permissions=["repo:admin"],
            approval_required=True,
            handler=release_tools.destructive_repo_operation,
        ),
    }
    return tools


def mcp_list_tools_payload() -> str:
    """JSON string suitable for MCP-style list_tools response."""

    reg = get_default_registry()
    return json.dumps([t.model_dump() for t in reg.list_tools()], indent=2)

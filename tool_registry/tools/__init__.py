"""Concrete tool handlers (mock by default; optional real GitHub when token present)."""

from tool_registry.tools import ci_tools, docs_tools, github_tools, release_tools, repo_scanner_tools, security_tools

HANDLER_MODULES = (
    github_tools,
    repo_scanner_tools,
    ci_tools,
    security_tools,
    release_tools,
    docs_tools,
)

__all__ = ["HANDLER_MODULES", "github_tools", "repo_scanner_tools", "ci_tools", "security_tools", "release_tools", "docs_tools"]

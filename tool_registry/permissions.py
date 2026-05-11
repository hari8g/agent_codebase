"""Role-to-tool permission matrix with YAML override support."""

from __future__ import annotations

import os
from functools import lru_cache
from pathlib import Path
from typing import Iterable

import yaml

from tool_registry.schemas import ToolDefinition

_REPO_ROOT = Path(__file__).resolve().parents[1]


def _policy_path() -> Path:
    return _REPO_ROOT / "policies" / "tool_permissions.yaml"


@lru_cache
def _yaml_permissions() -> dict:
    path = _policy_path()
    if not path.exists():
        return {}
    return yaml.safe_load(path.read_text(encoding="utf-8")) or {}


def _expand_role_tools(role: str, cache: dict[str, set[str]]) -> set[str]:
    if role in cache:
        return cache[role]
    data = _yaml_permissions().get("roles", {})
    cfg = data.get(role) or {}
    tools: set[str] = set(cfg.get("tools") or [])
    if "*" in tools:
        cache[role] = tools
        return tools
    for parent in cfg.get("inherits") or []:
        tools |= _expand_role_tools(parent, cache)
    cache[role] = tools
    return tools


def tools_for_role(role: str) -> set[str]:
    """Return tool names allowed for a role, including inherited tools."""
    expanded = _expand_role_tools(role, {})
    if "*" in expanded:
        return {"*"}
    return expanded


def approval_always_required(tool: str) -> bool:
    """Global approval list from policy YAML."""
    items = _yaml_permissions().get("approval_required") or []
    return tool in items or tool == "destructive_repo_operation"


def can_use_tool(user_role: str, tool: ToolDefinition) -> bool:
    """Return True if role may invoke tool (admin * except production still gated elsewhere)."""
    allowed = tools_for_role(user_role)
    if "*" in allowed:
        return True
    return tool.name in allowed


def user_has_permissions(user_permissions: Iterable[str], required: list[str]) -> bool:
    """Cognito-style permission strings (mock) must cover all required entries."""
    perms = set(user_permissions)
    return all(r in perms for r in required)

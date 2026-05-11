"""MCP-style tool registry with permissions, audit, and mock execution."""

from tool_registry.registry import ToolRegistry, get_default_registry

__all__ = ["ToolRegistry", "get_default_registry"]

"""Minimal MCP-style JSON-RPC surface for local integration tests.

This is not a full MCP stdio server; it exposes helper functions and an optional
HTTP router hook for future extension.
"""

from __future__ import annotations

import json
from typing import Any

from tool_registry.registry import ToolRegistry, get_default_registry
from tool_registry.schemas import ToolInvocation, ToolInvocationResult


def handle_jsonrpc_request(body: dict[str, Any], registry: ToolRegistry | None = None) -> dict[str, Any]:
    """Handle a tiny subset: ``tools/list`` and ``tools/call``."""

    reg = registry or get_default_registry()
    method = body.get("method")
    params = body.get("params") or {}
    req_id = body.get("id", 1)
    if method == "tools/list":
        tools = [t.model_dump() for t in reg.list_tools()]
        return {"jsonrpc": "2.0", "id": req_id, "result": {"tools": tools}}
    if method == "tools/call":
        name = params.get("name")
        arguments = params.get("arguments") or {}
        ctx = params.get("context") or {}
        result = reg.invoke(
            ToolInvocation(name=name, arguments=arguments),
            user_id=ctx.get("user_id", "anonymous"),
            user_role=ctx.get("role", "viewer"),
            user_permissions=ctx.get("permissions", []),
            repo=ctx.get("repo", ""),
            session_id=ctx.get("session_id", ""),
            human_approvals=set(ctx.get("human_approvals", [])),
        )
        return {"jsonrpc": "2.0", "id": req_id, "result": result.model_dump()}
    return {"jsonrpc": "2.0", "id": req_id, "error": {"code": -32601, "message": "Method not found"}}


def stdio_loop() -> None:
    """Placeholder stdio loop — reads one JSON line (for manual testing)."""

    import sys

    line = sys.stdin.readline()
    if not line:
        return
    resp = handle_jsonrpc_request(json.loads(line))
    sys.stdout.write(json.dumps(resp))
    sys.stdout.flush()

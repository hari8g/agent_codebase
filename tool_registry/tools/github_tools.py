"""GitHub-oriented tools with safe local mocks."""

from __future__ import annotations

import os
from typing import Any


def _mock_mode(ctx: dict[str, Any]) -> bool:
    return os.getenv("MOCK_TOOLS", "true").lower() == "true" or not os.getenv("GITHUB_TOKEN")


def search_codebase(args: dict[str, Any], ctx: dict[str, Any]) -> dict[str, Any]:
    query = args.get("query", "")
    repo = ctx.get("repo", "unknown")
    return {
        "matches": [
            {"path": "backend/reports/routes.py", "score": 0.9, "snippet": f"match:{query}"},
            {"path": "backend/reports/service.py", "score": 0.8},
        ],
        "repo": repo,
        "mock": _mock_mode(ctx),
    }


def read_file(args: dict[str, Any], ctx: dict[str, Any]) -> dict[str, Any]:
    path = args.get("path", "")
    return {"path": path, "content": f"# mock content for {path}", "mock": _mock_mode(ctx)}


def create_branch(args: dict[str, Any], ctx: dict[str, Any]) -> dict[str, Any]:
    branch = args.get("branch_name", "feature/mock-branch")
    if _mock_mode(ctx):
        return {"branch": branch, "status": "simulated", "message": "Branch creation simulated (MOCK_TOOLS or no token)."}
    # TODO: call GitHub API with GITHUB_TOKEN
    return {"branch": branch, "status": "created", "mock": False}


def propose_patch(args: dict[str, Any], ctx: dict[str, Any]) -> dict[str, Any]:
    return {
        "patch_preview": args.get("diff", ""),
        "files": args.get("files", []),
        "mock": _mock_mode(ctx),
    }


def apply_patch(args: dict[str, Any], ctx: dict[str, Any]) -> dict[str, Any]:
    return {"applied": True, "files": args.get("files", []), "mock": _mock_mode(ctx)}


def commit_changes(args: dict[str, Any], ctx: dict[str, Any]) -> dict[str, Any]:
    return {"commit_sha": "mock_sha_123", "message": args.get("message", ""), "mock": _mock_mode(ctx)}


def open_pull_request(args: dict[str, Any], ctx: dict[str, Any]) -> dict[str, Any]:
    base = args.get("base", "main")
    if base in ("main", "production") and args.get("force", False):
        return {"ok": False, "error": "direct_push_to_main_blocked", "mock": True}
    if _mock_mode(ctx):
        return {
            "ok": True,
            "pr_number": 4242,
            "url": "https://github.com/example/repo/pull/4242",
            "status": "simulated",
            "message": "PR opening simulated in local mock mode.",
        }
    return {"ok": True, "pr_number": 0, "mock": False}


def post_pr_comment(args: dict[str, Any], ctx: dict[str, Any]) -> dict[str, Any]:
    return {"comment_id": "mock-comment", "body": args.get("body", ""), "mock": _mock_mode(ctx)}

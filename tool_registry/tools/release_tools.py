"""Release management tools — staging/prod guarded."""

from __future__ import annotations

import os
from typing import Any


def update_changelog(args: dict[str, Any], ctx: dict[str, Any]) -> dict[str, Any]:
    version = args.get("version", "0.0.0")
    entry = args.get("entry", "")
    return {"version": version, "entry": entry, "status": "updated_mock", "mock": True}


def generate_release_notes(args: dict[str, Any], ctx: dict[str, Any]) -> dict[str, Any]:
    return {"notes": "Mock release notes generated.", "mock": True}


def create_release_candidate(args: dict[str, Any], ctx: dict[str, Any]) -> dict[str, Any]:
    return {"candidate": args.get("version", "1.0.0-rc1"), "mock": True}


def deploy_to_staging(args: dict[str, Any], ctx: dict[str, Any]) -> dict[str, Any]:
    return {"environment": "staging", "status": "simulated_success", "mock": True}


def deploy_to_production(args: dict[str, Any], ctx: dict[str, Any]) -> dict[str, Any]:
    # Real execution must never run from scaffold
    return {
        "environment": "production",
        "status": "blocked_by_default",
        "detail": "Production deploy is disabled in scaffold; requires human approval workflow.",
        "mock": True,
    }


def rollback_release(args: dict[str, Any], ctx: dict[str, Any]) -> dict[str, Any]:
    return {"status": "simulated_rollback", "version": args.get("version", ""), "mock": True}


def destructive_repo_operation(args: dict[str, Any], ctx: dict[str, Any]) -> dict[str, Any]:
    """Explicit high-risk placeholder tool."""

    return {"status": "not_executed", "reason": "Requires human approval", "mock": True}

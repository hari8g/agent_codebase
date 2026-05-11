"""Populate ``relevant_files`` using codebase memory and sample manifests."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from langgraph_agent.memory.codebase_memory import CodebaseMemory

_REPO_ROOT = Path(__file__).resolve().parents[2]


def _sample_manifest() -> dict[str, Any]:
    path = _REPO_ROOT / "examples" / "sample_repo_manifest.json"
    return json.loads(path.read_text(encoding="utf-8"))


def run(state: dict[str, Any]) -> dict[str, Any]:
    repo = state.get("repo", "")
    message = state.get("user_message", "").lower()
    cm = CodebaseMemory()
    hits = cm.search(repo, state.get("user_message", ""))
    manifest = None
    if not hits:
        manifest = _sample_manifest()
        hits = manifest.get("files", [])

    paths = [h["path"] for h in hits if isinstance(h, dict) and "path" in h]

    # Curated demo paths for the CSV + downtime scenario
    if "csv" in message and "downtime" in message:
        paths = [
            "backend/reports/routes.py",
            "backend/reports/service.py",
            "backend/common/exporters/csv_exporter.py",
            "frontend/pages/reports/DowntimeReport.tsx",
            "tests/reports/test_downtime.py",
            "docs/api/reports.md",
            "CHANGELOG.md",
        ]

    steps = state.get("trace_steps", []) + [{"step": "codebase_retrieval", "files": paths[:15]}]
    return {"relevant_files": paths, "indexer_manifest": manifest, "trace_steps": steps}

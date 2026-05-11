"""Append-only audit log for tool invocations (local JSONL by default)."""

from __future__ import annotations

import json
import os
import uuid
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from tool_registry.schemas import RiskLevel, ToolCallAuditRecord


def _audit_path() -> Path:
    base = Path(os.getenv("LOCAL_MEMORY_PATH", ".local_memory"))
    base.mkdir(parents=True, exist_ok=True)
    return base / "tool_audit.jsonl"


def append_audit(
    *,
    tool: str,
    user_id: str,
    role: str,
    repo: str,
    risk_level: RiskLevel,
    arguments: dict[str, Any],
    result_ok: bool,
) -> str:
    """Write one JSON line; returns audit_id."""
    audit_id = str(uuid.uuid4())
    record = ToolCallAuditRecord(
        audit_id=audit_id,
        tool=tool,
        user_id=user_id,
        role=role,
        repo=repo,
        risk_level=risk_level,
        arguments=arguments,
        result_ok=result_ok,
        timestamp_iso=datetime.now(tz=UTC).isoformat(),
    )
    path = _audit_path()
    with path.open("a", encoding="utf-8") as fh:
        fh.write(record.model_dump_json() + "\n")
    return audit_id


def read_recent_audits(limit: int = 50) -> list[dict[str, Any]]:
    """Read tail of audit file for debugging (local only)."""
    path = _audit_path()
    if not path.exists():
        return []
    lines = path.read_text(encoding="utf-8").splitlines()[-limit:]
    return [json.loads(line) for line in lines if line.strip()]

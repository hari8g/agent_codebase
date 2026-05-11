"""Repository manifest helpers."""

from __future__ import annotations

import json
from pathlib import Path

from fastapi import APIRouter, HTTPException

router = APIRouter(prefix="/repos", tags=["repos"])

_REPO_ROOT = Path(__file__).resolve().parents[3]


@router.get("/{repo}/manifest")
def repo_manifest(repo: str) -> dict:
    sample = _REPO_ROOT / "examples" / "sample_repo_manifest.json"
    if not sample.exists():
        raise HTTPException(status_code=404, detail="sample manifest missing")
    data = json.loads(sample.read_text(encoding="utf-8"))
    data["requested_repo"] = repo
    return data

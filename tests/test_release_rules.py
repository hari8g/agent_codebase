"""Release policy parsing tests."""

from __future__ import annotations

from pathlib import Path

import yaml


def test_release_policy_has_production_gates():
    root = Path(__file__).resolve().parents[1]
    data = yaml.safe_load((root / "policies" / "release_policy.yaml").read_text(encoding="utf-8"))
    gates = data["release_policy"]["gates"]["production"]["required"]
    assert "human_approval" in gates

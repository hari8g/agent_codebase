"""Tool permission matrix tests."""

from __future__ import annotations

import pytest

from tool_registry.permissions import approval_always_required, can_use_tool
from tool_registry.registry import get_default_registry


@pytest.fixture
def registry():
    return get_default_registry()


def test_viewer_cannot_create_branch(registry):
    reg_tool = registry.get_tool_definition("create_branch")
    assert can_use_tool("viewer", reg_tool) is False


def test_developer_can_create_branch(registry):
    reg_tool = registry.get_tool_definition("create_branch")
    assert can_use_tool("developer", reg_tool) is True


def test_release_manager_can_deploy_staging(registry):
    reg_tool = registry.get_tool_definition("deploy_to_staging")
    assert can_use_tool("release_manager", reg_tool) is True


def test_production_deploy_requires_approval_flag(registry):
    reg_tool = registry.get_tool_definition("deploy_to_production")
    assert reg_tool.approval_required is True
    assert approval_always_required("deploy_to_production") is True

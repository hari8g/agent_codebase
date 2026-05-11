"""Tool registry service placeholder."""

from __future__ import annotations

import aws_cdk as cdk
from aws_cdk import Stack
from constructs import Construct


class ToolRegistryStack(Stack):
    """Lambda or Fargate service hosting the MCP-style registry (placeholder)."""

    def __init__(self, scope: Construct, construct_id: str, **kwargs) -> None:
        super().__init__(scope, construct_id, **kwargs)

        cdk.Annotations.of(self).add_info("TODO: deploy FastAPI tool registry behind private API Gateway + IAM auth.")

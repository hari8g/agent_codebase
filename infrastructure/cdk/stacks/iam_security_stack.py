"""Cross-cutting IAM notes and baseline deny policies."""

from __future__ import annotations

import aws_cdk as cdk
from aws_cdk import Stack
from constructs import Construct


class IamSecurityStack(Stack):
    """Least-privilege placeholders for agent runtime and tool Lambdas."""

    def __init__(self, scope: Construct, construct_id: str, **kwargs) -> None:
        super().__init__(scope, construct_id, **kwargs)

        cdk.Annotations.of(self).add_info("TODO: add SCPs preventing agents from assuming overly broad roles.")

"""AgentCore runtime placeholder (wire real constructs when available)."""

from __future__ import annotations

import aws_cdk as cdk
from aws_cdk import Stack
from constructs import Construct


class AgentCoreStack(Stack):
    """Outputs IAM role and configuration placeholders for an AgentCore-hosted runtime."""

    def __init__(self, scope: Construct, construct_id: str, **kwargs) -> None:
        super().__init__(scope, construct_id, **kwargs)

        role = cdk.aws_iam.Role(
            self,
            "AgentCoreRuntimeRole",
            assumed_by=cdk.aws_iam.ServicePrincipal("lambda.amazonaws.com"),
            description="Placeholder role for AgentCore runtime execution",
        )

        cdk.CfnOutput(self, "AgentCoreRuntimeRoleArn", value=role.role_arn)
        cdk.Annotations.of(self).add_info("TODO: attach AgentCore-specific managed policies and VPC endpoints.")

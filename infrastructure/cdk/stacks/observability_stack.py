"""CloudWatch log groups and Langfuse configuration placeholders."""

from __future__ import annotations

import aws_cdk as cdk
from aws_cdk import Stack
from constructs import Construct


class ObservabilityStack(Stack):
    """Centralized logging for API, agent runtime, and tool executions."""

    def __init__(self, scope: Construct, construct_id: str, **kwargs) -> None:
        super().__init__(scope, construct_id, **kwargs)

        for idx, name in enumerate(("agentic-api", "agentic-agent", "agentic-tools")):
            cdk.aws_logs.LogGroup(
                self,
                f"logGroup{idx}",
                log_group_name=f"/aws/agentic/{name}",
                retention=cdk.aws_logs.RetentionDays.ONE_WEEK,
            )

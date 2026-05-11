"""Lambda placeholders for governed tools."""

from __future__ import annotations

import aws_cdk as cdk
from aws_cdk import Stack
from constructs import Construct


class LambdaToolsStack(Stack):
    """Creates stub Lambda functions mapped to tool actions."""

    def __init__(self, scope: Construct, construct_id: str, **kwargs) -> None:
        super().__init__(scope, construct_id, **kwargs)

        for idx, name in enumerate(("github_create_branch", "github_read_file", "ci_run_tests", "security_scan")):
            cdk.aws_lambda.Function(
                self,
                f"tool{name}{idx}",
                runtime=cdk.aws_lambda.Runtime.PYTHON_3_11,
                handler="index.handler",
                code=cdk.aws_lambda.Code.from_inline(
                    "def handler(event, context):\n"
                    "    return {'statusCode': 200, 'body': '{\"ok\": true, \"mock\": true}'}\n"
                ),
                function_name=f"agentic-tool-{name}",
            )

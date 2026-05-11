"""HTTP API scaffold for the control plane."""

from __future__ import annotations

import aws_cdk as cdk
from aws_cdk import Stack
from constructs import Construct


class ApiGatewayStack(Stack):
    """Front door for the FastAPI control plane."""

    def __init__(self, scope: Construct, construct_id: str, **kwargs) -> None:
        super().__init__(scope, construct_id, **kwargs)

        http_api = cdk.aws_apigatewayv2.HttpApi(self, "ControlPlaneHttpApi", api_name="agentic-control-plane")

        cdk.CfnOutput(self, "HttpApiUrl", value=http_api.api_endpoint)
        cdk.Annotations.of(self).add_info(
            "TODO: attach Cognito JWT authorizer and VPC Link integration to private ALB/Lambda."
        )

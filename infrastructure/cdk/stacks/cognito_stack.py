"""Cognito user pool scaffold with role-oriented groups."""

from __future__ import annotations

import aws_cdk as cdk
from aws_cdk import Stack
from constructs import Construct


class CognitoStack(Stack):
    """Creates a user pool, app client, and groups aligned to engineering roles."""

    def __init__(self, scope: Construct, construct_id: str, **kwargs) -> None:
        super().__init__(scope, construct_id, **kwargs)

        pool = cdk.aws_cognito.UserPool(
            self,
            "EngineeringUserPool",
            user_pool_name="agentic-engineering-users",
            self_sign_up_enabled=False,
            sign_in_aliases=cdk.aws_cognito.SignInAliases(email=True),
        )

        for group in ("viewer", "developer", "engineering_lead", "release_manager", "admin"):
            cdk.aws_cognito.CfnUserPoolGroup(self, f"Group{group}", group_name=group, user_pool_id=pool.user_pool_id)

        client = pool.add_client("api-client", auth_flows=cdk.aws_cognito.AuthFlow(user_password=True, user_srp=True))

        cdk.CfnOutput(self, "UserPoolId", value=pool.user_pool_id)
        cdk.CfnOutput(self, "UserPoolClientId", value=client.user_pool_client_id)

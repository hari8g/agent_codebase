"""Memory persistence (DynamoDB + S3 manifest bucket)."""

from __future__ import annotations

import aws_cdk as cdk
from aws_cdk import RemovalPolicy, Stack
from constructs import Construct


class MemoryStack(Stack):
    """Short/long-term memory tables and manifest storage."""

    def __init__(self, scope: Construct, construct_id: str, **kwargs) -> None:
        super().__init__(scope, construct_id, **kwargs)

        short_term = cdk.aws_dynamodb.Table(
            self,
            "ShortTermMemory",
            partition_key=cdk.aws_dynamodb.Attribute(name="session_id", type=cdk.aws_dynamodb.AttributeType.STRING),
            sort_key=cdk.aws_dynamodb.Attribute(name="sk", type=cdk.aws_dynamodb.AttributeType.STRING),
            billing_mode=cdk.aws_dynamodb.BillingMode.PAY_PER_REQUEST,
            time_to_live_attribute="ttl",
            removal_policy=RemovalPolicy.DESTROY,
        )

        long_term = cdk.aws_dynamodb.Table(
            self,
            "LongTermMemory",
            partition_key=cdk.aws_dynamodb.Attribute(name="repo", type=cdk.aws_dynamodb.AttributeType.STRING),
            sort_key=cdk.aws_dynamodb.Attribute(name="fact_id", type=cdk.aws_dynamodb.AttributeType.STRING),
            billing_mode=cdk.aws_dynamodb.BillingMode.PAY_PER_REQUEST,
            removal_policy=RemovalPolicy.DESTROY,
        )

        manifests = cdk.aws_s3.Bucket(
            self,
            "RepoManifests",
            removal_policy=RemovalPolicy.DESTROY,
            auto_delete_objects=True,
        )

        cdk.CfnOutput(self, "ShortTermTableName", value=short_term.table_name)
        cdk.CfnOutput(self, "LongTermTableName", value=long_term.table_name)
        cdk.CfnOutput(self, "ManifestBucketName", value=manifests.bucket_name)

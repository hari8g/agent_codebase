#!/usr/bin/env python3
"""CDK application entrypoint wiring placeholder stacks."""

from __future__ import annotations

import aws_cdk as cdk

from stacks.api_gateway_stack import ApiGatewayStack
from stacks.agentcore_stack import AgentCoreStack
from stacks.cognito_stack import CognitoStack
from stacks.iam_security_stack import IamSecurityStack
from stacks.lambda_tools_stack import LambdaToolsStack
from stacks.memory_stack import MemoryStack
from stacks.observability_stack import ObservabilityStack
from stacks.tool_registry_stack import ToolRegistryStack

app = cdk.App()

CognitoStack(app, "CognitoStack")
ApiGatewayStack(app, "ApiGatewayStack")
MemoryStack(app, "MemoryStack")
LambdaToolsStack(app, "LambdaToolsStack")
ToolRegistryStack(app, "ToolRegistryStack")
ObservabilityStack(app, "ObservabilityStack")
AgentCoreStack(app, "AgentCoreStack")
IamSecurityStack(app, "IamSecurityStack")

app.synth()

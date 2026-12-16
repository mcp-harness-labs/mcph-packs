"""The core pack's declarative token-budget doctor rule."""

import asyncio

import pytest
from mcph.config import StdioServerConfig
from mcph.mcp_client import ServerSnapshot, ToolInfo
from mcph.rules import Finding, RuleContext, Severity, run_rule


def check(rule, tools):
    snapshot = ServerSnapshot(
        server_name="demo",
        server_version="1.0.0",
        protocol_version="2024-11-05",
        startup_seconds=0.1,
        tools=tuple(tools),
    )
    context = RuleContext(
        server=StdioServerConfig(name="demo", transport="stdio", command="demo"),
        timeout=5.0,
        snapshot=snapshot,
    )
    return snapshot, list(asyncio.run(run_rule(rule, context)).findings)


@pytest.fixture
def rule(core_rules):
    return core_rules["core.tool_token_budget"]


def test_the_rule_is_a_connection_based_warning_for_both_transports(rule):
    assert rule.severity is Severity.WARN
    assert rule.transports == ("stdio", "http")
    assert rule.needs_connection


@pytest.mark.parametrize(
    ("weights", "messages"),
    [
        ([], []),
        ([1000] * 4, []),  # Both limits are inclusive.
        ([800] * 5, []),  # An aggregate of exactly 4,000 is allowed.
        ([801] * 5, ["server tool definitions consume 4005 tokens (maximum 4000)"]),
        ([1001], ["tool 'tool_0' consumes 1001 tokens (maximum 1000)"]),
        (
            [8001],
            [
                "server tool definitions consume 8001 tokens (maximum 4000)",
                "tool 'tool_0' consumes 8001 tokens (maximum 1000)",
            ],
        ),
        (
            [1001] * 5,
            [
                "server tool definitions consume 5005 tokens (maximum 4000)",
                *(f"tool 'tool_{i}' consumes 1001 tokens (maximum 1000)" for i in range(5)),
            ],
        ),
    ],
)
def test_token_budget_limits(rule, weights, messages):
    tools = [
        ToolInfo(name=f"tool_{i}", estimated_tokens=weight)
        for i, weight in enumerate(weights)
    ]
    _, findings = check(rule, tools)

    assert findings == [
        Finding(rule_id="core.tool_token_budget", severity=Severity.WARN, message=message)
        for message in messages
    ]


def test_oversized_real_tool_schema_triggers_both_limits(rule):
    schema = {
        "type": "object",
        "properties": {
            f"parameter_{i}": {"type": "string", "description": "large parameter description " * 15}
            for i in range(50)
        },
    }
    tool = ToolInfo(name="bulky_tool", description="A bulky tool", input_schema=schema)

    snapshot, findings = check(rule, [tool])

    assert tool.estimated_tokens > 4000
    assert snapshot.tools_tokens == tool.estimated_tokens
    assert findings == [
        Finding(
            "core.tool_token_budget",
            Severity.WARN,
            f"server tool definitions consume {snapshot.tools_tokens} tokens (maximum 4000)",
        ),
        Finding(
            "core.tool_token_budget",
            Severity.WARN,
            f"tool 'bulky_tool' consumes {tool.estimated_tokens} tokens (maximum 1000)",
        ),
    ]

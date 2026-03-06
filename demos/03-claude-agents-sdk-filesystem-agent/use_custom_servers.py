#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.12"
# dependencies = ["claude-agent-sdk"]
# ///
"""
Demonstrates using our custom MCP servers with the Claude Agent SDK.
Connects to BOTH the raw and FastMCP servers simultaneously.

Usage:
  uv run use_custom_servers.py
"""

import asyncio
import os
from claude_agent_sdk import query, ClaudeAgentOptions, ResultMessage

DEMO_DIR = os.path.abspath(os.path.dirname(__file__))


async def main():
    options = ClaudeAgentOptions(
        # You can connect to MULTIPLE MCP servers at once.
        # Each one is a separate subprocess communicating over stdio.
        mcp_servers={
            # Our raw Python server — no dependencies, pure stdlib
            "raw-demo": {
                "command": "python",
                "args": [os.path.join(DEMO_DIR, "raw_stdio_mcp_server.py")],
            },
            # Our FastMCP server — same tools, less boilerplate
            "fastmcp-demo": {
                "command": "uv",
                "args": ["run", os.path.join(DEMO_DIR, "fastmcp_stdio_server.py")],
            },
        },
        # Allow tools from both servers
        allowed_tools=["mcp__raw-demo__*", "mcp__fastmcp-demo__*"],
    )

    prompt = (
        "You have two MCP servers connected: 'raw-demo' and 'fastmcp-demo'. "
        "Both have a 'greet' and 'add' tool. "
        "Please: 1) greet 'Alice' using the raw server, "
        "2) greet 'Bob' using the fastmcp server, "
        "3) add 17 + 25 using either server. "
        "Show me the results."
    )

    async for message in query(prompt=prompt, options=options):
        if isinstance(message, ResultMessage) and message.subtype == "success":
            print(message.result)


asyncio.run(main())

# Example output:
# Here are the results from all three calls:

# | # | Action | Server Used | Result |
# |---|--------|-------------|--------|
# | 1 | Greet **Alice** | `raw-demo` | *"Hello, Alice! Greetings from a raw stdio MCP server."* |
# | 2 | Greet **Bob** | `fastmcp-demo` | *"Hello, Bob! Greetings from a FastMCP stdio server."* |
# | 3 | **17 + 25** | `fastmcp-demo` | **42** ✅ |

# A few interesting observations about the two servers:
# - **`raw-demo`** returns plain text strings directly.
# - **`fastmcp-demo`** wraps its responses in a JSON object with a `"result"` key — a common FastMCP convention.
# - Both servers work correctly, just with slightly different response formatting styles!

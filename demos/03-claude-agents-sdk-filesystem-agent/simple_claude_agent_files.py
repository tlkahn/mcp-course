# /// script
# requires-python = ">=3.12"
# dependencies = ["claude-agent-sdk"]
# ///

import asyncio
from claude_agent_sdk import query, ClaudeAgentOptions, ResultMessage
import os
import sys

async def main():
    project_dir = os.path.abspath(os.path.dirname(__file__))
    options = ClaudeAgentOptions(
        mcp_servers={
            "filesystem": {
                "command": "npx",
                "args": ["-y", "@modelcontextprotocol/server-filesystem", f"{project_dir}"]
            }
        },
        allowed_tools=["mcp__filesystem__*"]
    )

    async for message in query(prompt="List files in my project", options=options):
        if isinstance(message, ResultMessage) and message.subtype == "success":
            print(message.result)
            print(f"Num turns: {message.num_turns}")
            print(f"Total cost (USD): {message.total_cost_usd}")
            print(f"Usage: {message.usage}")

asyncio.run(main())


# =============================================================================
# HOW STDIO TRANSPORT WORKS — ILLUSTRATED
# =============================================================================
#
# The "mcp_servers" config above does NOT call a one-shot shell command.
# It launches a LONG-RUNNING SUBPROCESS that speaks JSON-RPC over stdin/stdout.
#
# Here's what happens under the hood:
#
#   ┌─────────────────────┐        stdin (JSON-RPC)        ┌─────────────────────────┐
#   │                     │  ─────────────────────────────► │                         │
#   │   Claude Agent SDK  │                                 │   MCP Server Process    │
#   │   (this script)     │  ◄───────────────────────────── │   (npx ... server-fs)   │
#   │                     │        stdout (JSON-RPC)        │                         │
#   └─────────────────────┘                                 └─────────────────────────┘
#
# Step-by-step:
#
#   1. SDK spawns:  npx -y @modelcontextprotocol/server-filesystem /some/path
#      This starts a Node.js process that STAYS RUNNING and listens on stdin.
#
#   2. SDK sends a JSON-RPC request to the process's stdin, e.g.:
#      --> {"jsonrpc":"2.0","method":"tools/list","id":1}
#
#   3. MCP server responds on stdout:
#      <-- {"jsonrpc":"2.0","result":{"tools":[{"name":"read_file",...}]},"id":1}
#
#   4. When the agent wants to call a tool, SDK sends:
#      --> {"jsonrpc":"2.0","method":"tools/call","params":{"name":"read_file","arguments":{"path":"/tmp/example.txt"}},"id":2}
#
#   5. MCP server executes the tool and responds:
#      <-- {"jsonrpc":"2.0","result":{"content":[{"type":"text","text":"file contents here"}]},"id":2}
#
#   6. When the session ends, SDK closes stdin and the subprocess exits.
#
#
# ANY executable that reads/writes JSON-RPC on stdin/stdout can be an MCP server:
#
#   # A Python MCP server
#   "command": "uv", "args": ["run", "my_server.py"]
#
#   # A Node.js MCP server (via npx)
#   "command": "npx", "args": ["-y", "@modelcontextprotocol/server-filesystem", "/path"]
#
#   # A compiled binary
#   "command": "/usr/local/bin/my-mcp-server", "args": ["--config", "prod.json"]
#
#   # A Docker container
#   "command": "docker", "args": ["run", "-i", "my-mcp-server-image"]
#
# The key insight: "command"+"args" is NOT "run a shell command and get output".
# It is "start a process and keep talking to it over stdio for the entire session".
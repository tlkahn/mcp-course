#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.12"
# dependencies = ["mcp[cli]>=1.0.0"]
# ///
"""
The same two tools (greet, add) as raw_stdio_mcp_server.py, but using FastMCP.
FastMCP handles all the JSON-RPC plumbing — you just write Python functions.

Usage:
  # Run directly (uv handles dependencies via the inline metadata above):
  uv run fastmcp_stdio_server.py

  # Test interactively with MCP Inspector:
  mcp dev fastmcp_stdio_server.py

  # Use as an MCP server in Claude Agent SDK:
  #   "mcp_servers": {
  #       "fastmcp-demo": {
  #           "command": "uv",
  #           "args": ["run", "fastmcp_stdio_server.py"]
  #       }
  #   }
"""

from mcp.server.fastmcp import FastMCP

mcp = FastMCP("fastmcp-demo")


@mcp.tool()
def greet(name: str) -> str:
    """Return a greeting for the given name."""
    return f"Hello, {name}! Greetings from a FastMCP stdio server."


@mcp.tool()
def add(a: float, b: float) -> float:
    """Add two numbers together."""
    return a + b


if __name__ == "__main__":
    # transport="stdio" means: read JSON-RPC from stdin, write to stdout.
    # Exactly the same protocol as raw_stdio_mcp_server.py, but FastMCP
    # generates the tool schemas, routes requests, and serializes responses
    # automatically.
    mcp.run(transport="stdio")

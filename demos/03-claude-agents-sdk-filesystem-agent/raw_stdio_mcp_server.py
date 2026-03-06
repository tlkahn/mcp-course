#!/usr/bin/env python3
"""
A bare-bones MCP server using ONLY the Python standard library.
No dependencies. No frameworks. Just stdin/stdout and JSON-RPC.

This demystifies what an MCP server actually IS: a process that reads
JSON-RPC requests from stdin and writes JSON-RPC responses to stdout.

Usage:
  # Test it manually — type JSON-RPC messages into stdin:
  python raw_stdio_mcp_server.py

  # Use it as an MCP server in Claude Agent SDK:
  #   "mcp_servers": {
  #       "raw-demo": {
  #           "command": "python",
  #           "args": ["raw_stdio_mcp_server.py"]
  #       }
  #   }

  # Or with MCP Inspector:
  #   mcp dev raw_stdio_mcp_server.py
  #   (won't work — Inspector expects the mcp SDK. Use fastmcp_stdio_server.py instead.)
"""

import json
import sys


def handle_request(request: dict) -> dict:
    """Route a JSON-RPC request to the appropriate handler."""
    method = request.get("method", "")
    req_id = request.get("id")

    # --- Initialize handshake ---
    if method == "initialize":
        return {
            "jsonrpc": "2.0",
            "id": req_id,
            "result": {
                "protocolVersion": "2024-11-05",
                "capabilities": {"tools": {}},
                "serverInfo": {"name": "raw-demo", "version": "0.1.0"},
            },
        }

    # --- List available tools ---
    if method == "tools/list":
        return {
            "jsonrpc": "2.0",
            "id": req_id,
            "result": {
                "tools": [
                    {
                        "name": "greet",
                        "description": "Return a greeting for the given name",
                        "inputSchema": {
                            "type": "object",
                            "properties": {
                                "name": {
                                    "type": "string",
                                    "description": "Name to greet",
                                }
                            },
                            "required": ["name"],
                        },
                    },
                    {
                        "name": "add",
                        "description": "Add two numbers together",
                        "inputSchema": {
                            "type": "object",
                            "properties": {
                                "a": {"type": "number", "description": "First number"},
                                "b": {"type": "number", "description": "Second number"},
                            },
                            "required": ["a", "b"],
                        },
                    },
                ]
            },
        }

    # --- Execute a tool ---
    if method == "tools/call":
        tool_name = request["params"]["name"]
        args = request["params"].get("arguments", {})

        if tool_name == "greet":
            text = f"Hello, {args['name']}! Greetings from a raw stdio MCP server."
        elif tool_name == "add":
            text = str(args["a"] + args["b"])
        else:
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "error": {"code": -32601, "message": f"Unknown tool: {tool_name}"},
            }

        return {
            "jsonrpc": "2.0",
            "id": req_id,
            "result": {"content": [{"type": "text", "text": text}]},
        }

    # --- Notifications (no response needed) ---
    if req_id is None:
        # Notifications like "notifications/initialized" don't get a response
        return None

    # --- Unknown method ---
    return {
        "jsonrpc": "2.0",
        "id": req_id,
        "error": {"code": -32601, "message": f"Method not found: {method}"},
    }


def main():
    """Read JSON-RPC messages from stdin, write responses to stdout. That's it."""
    # MCP uses newline-delimited JSON over stdio
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue

        try:
            request = json.loads(line)
        except json.JSONDecodeError:
            continue

        response = handle_request(request)
        if response is not None:
            sys.stdout.write(json.dumps(response) + "\n")
            sys.stdout.flush()  # Critical! SDK is waiting for this.


if __name__ == "__main__":
    main()


# =============================================================================
# TRY IT YOURSELF
# =============================================================================
#
# Run this script and paste these lines one at a time into stdin:
#
#   {"jsonrpc":"2.0","method":"initialize","id":1,"params":{"protocolVersion":"2024-11-05","capabilities":{},"clientInfo":{"name":"test","version":"0.1.0"}}}
#   {"jsonrpc":"2.0","method":"notifications/initialized"}
#   {"jsonrpc":"2.0","method":"tools/list","id":2}
#   {"jsonrpc":"2.0","method":"tools/call","id":3,"params":{"name":"greet","arguments":{"name":"World"}}}
#   {"jsonrpc":"2.0","method":"tools/call","id":4,"params":{"name":"add","arguments":{"a":17,"b":25}}}
#
# You'll see JSON-RPC responses printed back — that's the entire MCP protocol
# over stdio. The SDK does exactly this, just programmatically.

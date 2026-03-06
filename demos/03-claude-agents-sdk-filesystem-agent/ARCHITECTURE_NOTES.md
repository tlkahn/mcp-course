# Architecture Notes: file_reader_agent.py

## Overview

This file is a **teaching demo** that deliberately layers every Claude Agent SDK feature into a single file. The patterns used here are not standard best practices — they exist to illustrate SDK capabilities for the course.

## What the file contains

| Component | Lines | Purpose |
|---|---|---|
| Custom file tools | 81–341 | `@tool`-decorated functions for file I/O |
| Permission callback | 348–389 | Blocks access to system dirs and sensitive files |
| PreToolUse hook | 396–425 | Validates file paths before tool execution |
| PostToolUse hook | 432–455 | Monitors tool results for errors |
| `ExecutionTracker` dataclass | 462–521 | Manual bookkeeping of messages, tool calls, cost |
| `FileReaderAgent` class | 528–652 | Wraps `ClaudeSDKClient` + `ClaudeAgentOptions` |
| Demo runner | 659–731 | Runs sample queries and prints summaries |

## What's overengineered

### `FileReaderAgent` class

Wraps `ClaudeSDKClient` and `ClaudeAgentOptions` with no meaningful added behavior. You can configure options and call the client directly in a plain function. The class adds indirection without real value.

### `ExecutionTracker` dataclass

Manually counts messages, tracks tool calls, and computes cost — things the SDK's `ResultMessage` already partially provides. Only useful if you need a custom dashboard printout.

### Streaming text diff logic (lines 613–616)

Tracks `current_text` and slices `block.text[len(current_text):]` to stream incremental output. This is a low-level detail shown for educational purposes, not something you'd normally hand-roll.

## Minimal equivalent

The core functionality reduces to roughly this:

```python
from claude_agent_sdk import (
    ClaudeSDKClient, ClaudeAgentOptions, create_sdk_mcp_server,
    AssistantMessage, TextBlock,
)

async def main():
    file_server = create_sdk_mcp_server(
        name="file-reader", version="1.0.0",
        tools=[read_file, list_directory, file_info, search_in_file],
    )

    options = ClaudeAgentOptions(
        mcp_servers={"files": file_server},
        allowed_tools=[
            "mcp__files__read_file",
            "mcp__files__list_directory",
            "mcp__files__file_info",
            "mcp__files__search_in_file",
        ],
    )

    async with ClaudeSDKClient(options=options) as client:
        await client.query("List the files in the current directory")
        async for message in client.receive_response():
            if isinstance(message, AssistantMessage):
                for block in message.content:
                    if isinstance(block, TextBlock):
                        print(block.text)
```

Everything else — permission callbacks, hooks, tracker, wrapper class — is optional and can be added incrementally as needed.

## When to use these patterns

| Pattern | Use when... |
|---|---|
| Permission callback | You need to enforce access control policies in production |
| PreToolUse / PostToolUse hooks | You need validation or monitoring beyond what permissions provide |
| Custom tracker | You need detailed execution metrics for logging, billing, or dashboards |
| Wrapper class | You have multiple agents with different configurations to manage |

For simple scripts and prototypes, skip all of these and use the SDK directly.

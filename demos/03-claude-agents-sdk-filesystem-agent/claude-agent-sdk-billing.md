# Claude Agent SDK 的计费方式

`claude_agent_sdk` 是 Anthropic 官方提供的 Python SDK，用于在代码中调用 Claude Code 的能力。很多开发者在使用它时会产生一个疑问：它到底扣的是 API 额度，还是我的 Claude Code 订阅？

## 一、SDK 的工作原理

要理解计费方式，首先要知道 `claude_agent_sdk` 是怎么运行的。

它的核心机制很简单：**SDK 在后台启动了一个 Claude Code CLI（`claude`）子进程**。你可以把它想象成一个"遥控器"——你在 Python 代码里按按钮，它替你操作终端里的 `claude` 命令。

整个调用链如下。

```
+------------------+     +------------------+     +------------------+
|  你的 Python 代码 | --> | claude_agent_sdk | --> | Claude Code CLI  |
|  (query 调用)     |     | (子进程管理)      |     | (实际执行)        |
+------------------+     +------------------+     +------------------+
```

因此，SDK 使用的认证方式和计费方式，**完全取决于你的 CLI 是如何配置的**。

## 二、两种认证方式，两种计费

Claude Code CLI 支持两种认证方式，对应两种完全不同的计费模式。

**（1）OAuth 登录（订阅计费）**

如果你通过 `claude login` 登录了 Claude 账号，CLI 会使用 OAuth 认证。这种方式下，所有用量都从你的 **Pro（$20/月）或 Max（$100-$200/月）订阅额度** 中扣除。

```bash
# 查看当前登录状态
claude login --status
```

**（2）API Key（按量计费）**

如果你设置了 `ANTHROPIC_API_KEY` 环境变量，CLI 会使用 API Key 认证。这种方式下，费用按 token 数量计算，从你的 **API 预付额度** 中扣除。

```bash
# 设置 API Key
export ANTHROPIC_API_KEY=sk-ant-xxxxx
```

上面两种方式中，大多数开发者日常使用的是第一种——直接用订阅账号登录。

## 三、一段代码看明白

下面是一个典型的 SDK 调用示例。

```python
from claude_agent_sdk import query, ClaudeAgentOptions, ResultMessage

options = ClaudeAgentOptions(
    max_turns=3,
    system_prompt="You are a helpful assistant."
)

async for message in query(prompt="List files in my project", options=options):
    if isinstance(message, ResultMessage) and message.subtype == "success":
        print(message.result)
        print(f"Num turns: {message.num_turns}")
        print(f"Total cost (USD): {message.total_cost_usd}")
```

上面代码中，`message.total_cost_usd` 会返回本次调用的成本（美元）。但请注意：**如果你用的是 Max 订阅，这个数字只是"等价成本"，实际费用已包含在月费中，不会额外扣款**。

这就好比你办了健身房年卡，每次锻炼时刷卡机显示"本次价值 50 元"，但你并不需要真的掏 50 元——因为年费已经包含了。

## 四、历史背景

SDK 最初只支持 API Key 认证，这意味着即使你已经购买了 Max 订阅（$200/月），使用 SDK 编程时仍然要另外购买 API 额度，造成"双重付费"的问题。

社区在 [GitHub Issue #559](https://github.com/anthropics/claude-agent-sdk-python/issues/559) 中反馈了这个问题。最终 Anthropic 通过支持 OAuth Token 解决了它。

```bash
# 手动设置 OAuth Token（通常不需要，claude login 会自动处理）
claude setup-token
export CLAUDE_CODE_OAUTH_TOKEN=your_token_here
```

上面命令中，`claude setup-token` 会引导你完成 OAuth 授权流程，生成的 Token 可以通过环境变量传递给 SDK。

## 五、如何确认自己的计费方式

运行以下命令，确认你当前的认证状态。

```bash
# 检查登录状态
claude login --status

# 查看配置
claude config list
```

如果输出显示你已通过 OAuth 登录，那么 SDK 调用走的就是订阅额度。如果你设置了 `ANTHROPIC_API_KEY`，走的就是 API 按量计费。

## 六、费用对比

对于高频使用者，两种方式的成本差异巨大。

```
+------------------+--------------------+--------------------+
|                  |   API 按量计费      |   Max 订阅          |
+------------------+--------------------+--------------------+
|  计费方式         | 按 token 数量       | 固定月费            |
|  Opus 输入价格    | $5 / 百万 token    | 包含在月费中         |
|  Opus 输出价格    | $25 / 百万 token   | 包含在月费中         |
|  适合场景         | 偶尔调用            | 日常开发            |
|  10B token 成本   | ~$15,000           | ~$800（Max 20x）   |
+------------------+--------------------+--------------------+
```

上面表格中可以看到，对于重度用户来说，Max 订阅可以节省高达 **93%** 的费用。

## 七、小结

（1）`claude_agent_sdk` 的 `query` 函数通过 Claude Code CLI 子进程工作。

（2）计费方式取决于 CLI 的认证配置：OAuth 登录用订阅额度，API Key 用按量计费。

（3）大多数开发者通过 `claude login` 登录，因此默认使用订阅额度。

（4）`total_cost_usd` 字段始终会返回等价成本，但不代表会额外扣费。

## 参考链接

- [Claude Agent SDK Python - GitHub](https://github.com/anthropics/claude-agent-sdk-python)
- [Issue #559: Agent SDK should support Max plan billing](https://github.com/anthropics/claude-agent-sdk-python/issues/559)
- [Using Claude Code with your Pro or Max plan](https://support.claude.com/en/articles/11145838-using-claude-code-with-your-pro-or-max-plan)
- [Manage costs effectively - Claude Code Docs](https://code.claude.com/docs/en/costs)

（完）

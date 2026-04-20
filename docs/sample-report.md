# Token Shield Audit: example-chatbot

This is a sample report so you know what the skill outputs. It is based on a fictional chatbot repo.

## Summary

- LLM surface: Anthropic SDK, 2 entry points, 14 tools, 1 MCP server
- Findings: 1 extreme, 3 high, 2 medium
- Top wins:
  1. Drop `reasoning_effort="high"` default (src/agent.py:22). Saves 60 to 80% per turn.
  2. Switch to `previous_response_id` (src/agent.py:84). Stops linear history growth.
  3. Add concise mode to the `search_docs` tool (src/tools/search.py:45). Cuts tool output by ~65%.

## Findings

### [EXTREME] Full history replay

- Evidence: `src/agent.py:84` ... `messages.append(user_msg); messages.append(assistant_msg)`
- Why it wastes tokens: the whole transcript is resent on every turn. A 50-turn thread with 1k tokens per turn costs 25 times more by turn 50 than by turn 1.
- Fix: use the Anthropic conversation API with `previous_response_id`, or compact old turns into a state summary before the next call.
- Effort: small.

### [HIGH] High reasoning effort by default

- Evidence: `src/agent.py:22` ... `client.messages.create(..., reasoning_effort="high")`
- Why it wastes tokens: reasoning tokens are billed as output. The Wharton study found high effort adds 2 to 3 percent accuracy and 20 to 80 percent latency. Not worth it for the greeting and lookup paths.
- Fix: default to `reasoning_effort="low"`. Only raise it on the two paths where evals show a real lift.
- Effort: trivial.

### [HIGH] MCP schema bloat

- Evidence: `mcp.json:1-45` ... 3 MCP servers loaded up front, 38 tools total
- Why it wastes tokens: tool schemas live in the prompt prefix on every call, even when unused.
- Fix: enable Anthropic's tool-search beta, or split the MCP config by task and load only the one you need for the current turn.
- Effort: small.

### [HIGH] Verbose tool results

- Evidence: `src/tools/search.py:45` ... `return json.dumps(full_response)`
- Why it wastes tokens: search results return the whole API body. Anthropic's concise format for a similar Slack tool uses about one third of the tokens.
- Fix: add a `response_format` parameter with `concise` as default. Only return full body when the caller asks for it.
- Effort: small.

### [MEDIUM] No token counting before send

- Evidence: entire repo, no hits for `count_tokens` or `tiktoken`
- Why it wastes tokens: you cannot catch a budget breach before you pay for it.
- Fix: call `client.messages.count_tokens` before every send. Log the result. Block sends over a configured cap.
- Effort: small.

### [MEDIUM] Uncapped retry loop

- Evidence: `src/agent.py:110` ... `while not done:` with no max iteration count
- Why it wastes tokens: one field report showed a 100-iteration retry loop after a tool returned a malformed response. That can multiply token cost by 100 for one failed turn.
- Fix: add `max_iterations = 25`. Log and surface when the cap trips.
- Effort: trivial.

## Quick wins (apply first)

1. `src/agent.py:22` drop the high reasoning default.
2. `src/agent.py:110` add a retry cap.
3. `src/tools/search.py:45` add a concise response format.

## Deferred or needs design discussion

- Full history replay at `src/agent.py:84` depends on how you persist conversation state. Switching to `previous_response_id` may need a small storage refactor.
- MCP schema bloat may be better solved at the framework level once Anthropic's tool-search beta is generally available.

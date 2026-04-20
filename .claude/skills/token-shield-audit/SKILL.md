---
name: token-shield-audit
description: Audit a codebase for LLM token waste. Finds patterns like full chat history replay, oversized tool catalogs, verbose tool results, missing compaction, uncapped retry loops, raw images or PDFs in prompts, cache-busting prefixes, and unnecessary multi-agent fan-out. Use when a user wants to review or shrink token cost in an LLM or agent project.
---

# Token Shield Audit

Scan an LLM or agent codebase, find token waste, and write a short report. The report gives a file path, a line number, why it wastes tokens, and one concrete fix.

## When to run it

Run this skill when:

- The user asks to audit, profile, or cut token usage or cost.
- The user says things like "context window keeps filling up", "tokens jumped after we added an MCP server", "the thread just keeps growing", or "the agent loop never stops".
- A new agent, tool, or RAG pipeline is about to ship.

## Inputs

- `path` (default: current directory). The folder to audit.
- `vendor` (optional: openai, anthropic, google, or mixed). Narrows which SDK calls to search for.

## Steps

### 1. Find the LLM surface

Before grepping for waste, list where the code actually talks to a model:

- SDK imports: `openai`, `anthropic`, `@anthropic-ai/sdk`, `google-genai`, `@google/genai`, `langchain`, `langgraph`, `llamaindex`, `autogen`, `crewai`, `vercel/ai`.
- MCP config files: `mcp.json`, `.mcp/`, `claude_desktop_config.json`.
- Tool and function schemas: `tools=[...]`, `@tool`, `function_declarations`.
- Chat state: message arrays, `messages.append`, memory stores, vector stores.

If no LLM surface exists in the repo, stop and ask the user what they want audited.

### 2. Scan for waste patterns

For every hit, write down the file path, the line number, a short quote from the line, and the impact band (Medium, High, or Extreme).

| # | Pattern | Impact | What to look for |
|---|---------|--------|------------------|
| 1 | Full history replay | High to Extreme | `messages.append`, manual transcript concat, no `previous_response_id` or native conversation ref |
| 2 | Long system prompt with many examples | Medium to High | System prompts over 2k tokens, hard-coded rule lists |
| 3 | High reasoning effort by default | Medium to High | `reasoning_effort="high"`, large `thinking_budget`, extended thinking always on |
| 4 | Self-consistency, Tree-of-Thought, critique loops | High to Extreme | `n=` above 1, loops over LLM calls, planner plus critic scaffolds |
| 5 | Duplicate retrieval (RAG plus memory) | Medium to High | Vector retrieval and chat memory feeding the same prompt, no dedupe |
| 6 | Raw media in prompts | Medium to Extreme | Base64 images, full PDF text, uncompressed screenshots, raw OpenAPI dumps |
| 7 | Oversized tool catalog or MCP bloat | High to Extreme | `tools=` lists over 20 entries, many MCP servers loaded up front, no tool search |
| 8 | Verbose tool results | High | Tools return whole files, long logs, or full API bodies with no pagination or concise mode |
| 9 | Cache-busting dynamic prefix | Medium to High | Timestamps, UUIDs, or user names placed before static instructions; tool list changes mid-session |
| 10 | Uncapped retry loops | Medium to High | `while True:` around LLM calls, no max retry, non-idempotent tool wrappers |
| 11 | Multi-agent fan-out by default | High to Extreme | Planner, critic, executor swarms; parallel subagents that pass full transcripts |
| 12 | Missing compaction or offload | High | No truncation of old messages, no offload above a token cap, no observation masking |
| 13 | No token counting before send | Foundational | No `count_tokens`, `tiktoken`, or usage checks before assembling a request |
| 14 | No streaming and no length cap | Medium | Long outputs with no `stream=True`, no `max_tokens`, no stop sequences |
| 15 | Interactive APIs for offline work | Medium | Bulk jobs that could use the 50% cheaper batch API |

### 3. Score each finding

For every finding, note:

- Impact band (Medium, High, Extreme).
- Blast radius (per call, per turn, or per session).
- Fix effort: trivial (config change), small (helper function), structural (architecture change).

### 4. Write the report

Output a single Markdown file with this structure. No intro paragraph, no wrap-up.

```md
# Token Shield Audit: <project>

## Summary
- LLM surface: <vendors, entry points, tools, MCP servers>
- Findings: <count extreme, count high, count medium>
- Top wins: <up to three, ordered by impact over effort>

## Findings

### [EXTREME] <pattern name>
- Evidence: `path/to/file.py:42` ... `<short quote from the line>`
- Why it wastes tokens: <one sentence>
- Fix: <one concrete change, with the API or feature name>
- Effort: trivial, small, or structural

(repeat per finding, grouped by impact band)

## Quick wins
1. ...
2. ...

## Deferred or needs design discussion
- ...
```

## Hard rules

1. Every finding needs a real file path and line number. No guesses.
2. Do not suggest a fix that depends on a feature the vendor SDK in use does not support. Check the SDK first.
3. Do not change code. This skill only reads and reports. If the user wants fixes applied, finish the report, then ask before editing.
4. If the audit surface is large (more than 200 LLM-related files), sample by entry point and say so in the report.

## Fix reference (cite these by name in findings)

- Token counting: `client.messages.count_tokens` (Anthropic), `tiktoken` (OpenAI), `count_tokens` (Gemini).
- Prefix caching: put static content first. OpenAI auto-caches at 1024 tokens or more. Anthropic uses `cache_control`. Gemini uses `cached_contents`.
- Native conversation refs: OpenAI `previous_response_id`, Anthropic conversation API.
- Tool search and deferred loading: Anthropic tool-search beta, OpenAI function-search.
- Compaction: Anthropic context editing, OpenAI conversation compaction.
- Concise tool outputs: response-format flags, pagination, file-handle returns, observation masking.
- Batch APIs: 50% cheaper on OpenAI, Anthropic, and Google for offline jobs.
- Reasoning headroom: reserve at least 25k tokens for reasoning plus output on reasoning models.

## Budget defaults

- Soft warn at 70% of the context window.
- Compact or offload at 85%.
- Hard stop or split the task at 95%.
- Max retries: 2. Max vote samples: 3. Max planner-critic depth: 2.

# Getting started

A five minute walkthrough for first-time users.

## 1. Install Claude Code

Go to https://claude.com/claude-code and follow the install steps for your OS.

To confirm it works, open a terminal in any folder and run:

```
claude
```

You should see the Claude Code prompt.

## 2. Get the skill

You have two options.

**Option A: clone the repo.** Good if you want the research notes and sample report alongside.

```
git clone https://github.com/your-org/token-shield.git
cd token-shield
```

**Option B: copy just the skill.** Good if you only want the audit tool and nothing else.

Copy the folder `.claude/skills/token-shield-audit/` into either of these locations:

- `~/.claude/skills/` to use the skill in every project on your machine.
- `<your-project>/.claude/skills/` to use the skill only in one project.

That is all the install.

## 3. Run your first audit

Open Claude Code in the project you want to audit and say:

> Run token-shield-audit on this repo.

Claude Code will find the LLM code in the project, scan for the 15 waste patterns, and write a report back in the chat.

## 4. Read the report

The report has this shape:

```
# Token Shield Audit: <project>

## Summary
- LLM surface: Anthropic SDK, 3 entry points, 12 tools, 1 MCP server
- Findings: 2 extreme, 5 high, 4 medium
- Top wins: ...

## Findings
### [EXTREME] Full history replay
- Evidence: src/agent.py:84 - `messages.append(user_msg)`
- Why it wastes tokens: the full transcript is resent on every turn.
- Fix: use `previous_response_id` from the Anthropic SDK.
- Effort: small.
...
```

A full example is at [`sample-report.md`](./sample-report.md).

## 5. Apply the fixes

The skill does not change code. After you read the report you can:

- Ask Claude Code to apply a specific fix, for example: "apply the fix for finding 3".
- Apply fixes by hand using the cited API name.
- Ignore findings you do not care about. The report is advisory.

## 6. Use Token Shield in your daily work

Copy [`../agent-prompt.txt`](../agent-prompt.txt) into your agent's rules file. It has paste instructions for Claude Code, Cursor, Cline, Aider, and Continue. From then on, the agent will follow the token budget rules while it writes new LLM code.

## Troubleshooting

**The skill did not trigger when I asked for an audit.**
Say the skill name directly: "run token-shield-audit". You can also type `/token-shield-audit` if Claude Code exposes it as a slash command on your version.

**The audit found nothing.**
The project probably has no LLM code that Token Shield recognizes. Check the SDK import list in [`SKILL.md`](../.claude/skills/token-shield-audit/SKILL.md). If your SDK is missing, open a pull request to add it.

**The report is very long.**
That is a signal, not a bug. Start with the "Quick wins" section. Ignore the "Deferred" section until later.

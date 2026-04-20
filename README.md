# Token Shield

Audit LLM and AI agent codebases for token waste. Get a short report that tells you which line is burning money and how to fix it.

## What it does

Token Shield is a [Claude Code](https://docs.claude.com/claude-code) skill that scans your repo for 15 known patterns that inflate LLM token usage. For each hit it gives you:

1. The file path and line number.
2. Why that line wastes tokens.
3. One concrete fix, named by API or SDK feature.
4. An impact band (Medium, High, Extreme) and a fix-effort estimate.

Patterns it catches include:

- Replaying the whole chat history on every turn.
- Loading 50 MCP tools when 3 would do.
- Returning raw tool output that dwarfs the actual task.
- Running high reasoning effort on trivial lookups.
- Uncapped retry loops that never stop.
- Base64 images and raw PDFs sitting in the prompt.
- Cache-busting dynamic prefixes.
- Multi-agent fan-out that ships the whole transcript to every agent.

The full list is in [`.claude/skills/token-shield-audit/SKILL.md`](./.claude/skills/token-shield-audit/SKILL.md).

## Quick start

1. Install Claude Code from https://claude.com/claude-code.
2. Clone this repo, or drop the `.claude/skills/token-shield-audit/` folder into any project.
3. In Claude Code, say: `run token-shield-audit on this repo`.
4. Read the report it writes.

That is the whole install.

## Who this is for

**Beginners.** You do not need a machine learning background. The skill is one Markdown file. If you can read a README, you can read the skill.

**Pros.** The skill is deterministic, grep-based, and vendor-aware (OpenAI, Anthropic, Google, plus common agent frameworks like LangChain, LangGraph, AutoGen, CrewAI, Vercel AI). Reports cite file and line, impact band, and a specific fix API.

## Use it in your own projects

Copy [`agent-prompt.txt`](./agent-prompt.txt) into your agent's rules file or system prompt. The file has paste instructions for Claude Code, Cursor, Cline, Aider, and Continue. Once pasted, the agent will follow Token Shield's token budget rules on every task.

## Repo layout

```
.
├── README.md           this file
├── CLAUDE.md           rules Claude Code follows when working in THIS repo
├── LICENSE             MIT
├── CONTRIBUTING.md     how to send a pull request
├── agent-prompt.txt    paste-ready rules for your own agent
├── .claude/
│   └── skills/
│       └── token-shield-audit/
│           └── SKILL.md    the skill itself
└── docs/
    ├── getting-started.md  5 minute walkthrough
    ├── tech-stack.md       what the project is built with
    ├── tech-stack.docx     same content, Word format
    ├── sample-report.md    what the audit output looks like
    ├── waste-patterns.md   65+ pattern catalog from public research
    ├── playbook.md         mechanics and mitigations
    └── regenerate-docx.py  rebuilds tech-stack.docx from the Markdown
```

## Links

- Getting started: [`docs/getting-started.md`](./docs/getting-started.md)
- The skill: [`.claude/skills/token-shield-audit/SKILL.md`](./.claude/skills/token-shield-audit/SKILL.md)
- Sample report: [`docs/sample-report.md`](./docs/sample-report.md)
- Research: [`docs/waste-patterns.md`](./docs/waste-patterns.md), [`docs/playbook.md`](./docs/playbook.md)

## Contributing

Small fixes, new patterns, and better fix references are welcome. See [`CONTRIBUTING.md`](./CONTRIBUTING.md).

## License

MIT. See [`LICENSE`](./LICENSE).

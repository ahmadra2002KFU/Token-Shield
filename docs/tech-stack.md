# Tech stack

Token Shield is an open source tool that checks LLM and AI agent code for things that waste tokens. This page lists the tech the project uses. It is written for people new to the repo.

## What the project does

You run it on a repo. It reads the code, looks for 15 known waste patterns, and writes a short report. Each finding points to a file and line, says why it is wasteful, and gives one fix.

## What it is built with

- **Claude Code.** The runtime. Anthropic's CLI and IDE agent. It loads skills from `.claude/skills/` and runs them when they match the user's request. You do not write any code to make a skill run.
- **Markdown (SKILL.md).** The skill is one Markdown file with a short YAML header. That is the whole program. If you can write a README, you can write a skill.
- **Bash and ripgrep.** Used to search the target codebase for waste patterns. Both ship with Claude Code on Windows, macOS, and Linux.
- **Python 3 (optional).** Only used for small helper scripts, like the one that regenerates `tech-stack.docx`. The core skill does not need Python.
- **Git and GitHub.** Standard version control. The repo is public. Contributions go through pull requests.

## What you do not need

- No machine learning background.
- No need to call any LLM API yourself.
- No web framework. No build step.

## Quick start

1. Install Claude Code from https://claude.com/claude-code.
2. Clone this repo and open it in Claude Code.
3. In the Claude Code prompt, say: run token-shield-audit on this repo.
4. To change the skill, edit `.claude/skills/token-shield-audit/SKILL.md` and open a pull request.

## Where to read more

- Claude Code docs: https://docs.claude.com/claude-code
- The skill: [`../.claude/skills/token-shield-audit/SKILL.md`](../.claude/skills/token-shield-audit/SKILL.md)
- Research behind the patterns: [`playbook.md`](./playbook.md) and [`waste-patterns.md`](./waste-patterns.md)

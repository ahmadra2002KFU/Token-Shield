# Token Shield: rules for Claude Code when working in this repo

You are helping maintain the Token Shield open source project. Follow these rules on every change.

## Scope

Token Shield is a single Claude Code skill plus research notes and a short doc set. It is not a Python package, not a web service, not a framework. Keep it that way.

## Writing style

- No em dashes. Use commas or two sentences.
- Short sentences. Trust the reader.
- No AI filler words: avoid "furthermore", "moreover", "crucial", "pivotal", "landscape", "evolving", "dive into", "ensure".
- No rule of three for decoration. Use two or four items if they are real.
- No bold for emphasis on every other phrase.
- Headings are sentence case.

## File rules

- The skill lives at `.claude/skills/token-shield-audit/SKILL.md`. Do not move it.
- Research and user-facing docs both live in `docs/`. Markdown first. Word is a secondary format.
- Do not delete research sources (`docs/waste-patterns.md`, `docs/playbook.md`). If you update one, keep the citations.
- Top-level docs (`README.md`, `LICENSE`, `CONTRIBUTING.md`, this file) follow GitHub conventions. Do not rename them.

## When editing the skill

- Every pattern needs a real-world example citable from public research or vendor docs.
- Every fix must name a concrete API, SDK flag, or vendor feature.
- Keep the table format. Do not turn it into paragraphs.
- Keep the hard rules section short. Four rules is the cap.

## When adding a new pattern

1. Add one row to the table in `SKILL.md`.
2. Add a short entry in `docs/waste-patterns.md` with a source link.
3. If the pattern has a matching fix API, add it to the fix reference list in `SKILL.md`.

## When touching research files

- These are long. Do not rewrite them casually.
- If you add a citation, keep the existing citation format.
- If you remove a claim, explain why in the pull request.

## When changing tech-stack.docx

- Edit `docs/regenerate-docx.py`, then run it from the repo root. Do not edit the docx by hand.
- Update `docs/tech-stack.md` at the same time so the two match.

## Commits and pull requests

- One logical change per pull request.
- Commit messages: short present tense, for example `add MCP schema dedup pattern to SKILL.md`.
- Link to the research source in the pull request description when you add a pattern.

## What not to do

- Do not add a build step.
- Do not add dependencies beyond Bash, ripgrep, and Python standard library plus `python-docx`.
- Do not add CI that runs on every push. A lint check on pull requests is fine.
- Do not add telemetry.

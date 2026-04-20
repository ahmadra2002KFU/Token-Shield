# Contributing to Token Shield

Thanks for helping. Token Shield is small on purpose. Keep pull requests small too.

## What we welcome

- **Bug fixes** in the skill (wrong pattern, wrong fix reference, dead link).
- **New waste patterns** if you can point to a real-world example (GitHub issue, blog post, vendor doc).
- **Better fix references** that cite a concrete API or SDK feature.
- **Doc improvements** that make the README, getting-started, or sample report easier to read.
- **Vendor coverage** for SDKs not yet in the list (Mistral, Cohere, xAI, and so on).

## What to skip

- Please do not rewrite the skill as a Python package. The whole point is that it is one Markdown file.
- Please do not add heavy dependencies. Bash and ripgrep only.
- Please do not add patterns based on speculation. If there is no public evidence, do not file it.

## How to send a change

1. Fork the repo.
2. Make your change on a branch.
3. If you add a pattern, also add one line to the table in `SKILL.md` and a short entry in `docs/waste-patterns.md` with a link to the source.
4. Open a pull request. In the description, say what the change is and why it matters.

## Style

- No em dashes. Use commas or two sentences.
- Short sentences. Trust the reader.
- Cite vendor features by name (for example `cache_control`, not "caching thing").
- One fix per finding in the skill. Do not pile up alternatives.

## Code of conduct

Be kind. Assume good faith. If you disagree with a pull request, say why in one short comment and move on.

## Questions

Open a GitHub issue with the label `question`. Short questions are fine.

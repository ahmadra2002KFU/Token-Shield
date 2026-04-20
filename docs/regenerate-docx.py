from docx import Document
from docx.shared import Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH
import os

doc = Document()

style = doc.styles["Normal"]
style.font.name = "Calibri"
style.font.size = Pt(11)

title = doc.add_heading("Token Shield: Tech Stack", level=0)
title.alignment = WD_ALIGN_PARAGRAPH.LEFT

doc.add_paragraph(
    "Token Shield is an open source tool that checks LLM and AI agent code for things "
    "that waste tokens and money. This page lists the tech the project uses. It is "
    "written for people who are new to the repo."
)

doc.add_heading("What the project does", level=1)
doc.add_paragraph(
    "You run it on a repo. It reads the code, looks for 15 known waste patterns, and "
    "writes a short report. Each finding points to a file and line, says why it is "
    "wasteful, and gives one fix."
)

doc.add_heading("What it is built with", level=1)

items = [
    ("Claude Code",
     "The runtime. It is Anthropic's CLI and IDE agent. It loads skills from "
     ".claude/skills/ and runs them when they match the user's request. You do not "
     "write any code to make a skill run."),
    ("Markdown (SKILL.md)",
     "The skill is one Markdown file with a short YAML header. That is the whole "
     "program. If you can write a README, you can write a skill."),
    ("Bash and ripgrep",
     "Used to search the target codebase for waste patterns. Both already ship with "
     "Claude Code on Windows, macOS, and Linux."),
    ("Python 3 (optional)",
     "Only used for small helper scripts, like the one that made this document. The "
     "core skill does not need Python."),
    ("Git and GitHub",
     "Standard version control. The repo is public. Contributions go through pull "
     "requests."),
]

for name, desc in items:
    p = doc.add_paragraph(style="List Bullet")
    run = p.add_run(name + ". ")
    run.bold = True
    p.add_run(desc)

doc.add_heading("What you do not need", level=1)
for t in [
    "No machine learning background.",
    "No need to call any LLM API yourself.",
    "No web framework. No build step.",
]:
    doc.add_paragraph(t, style="List Bullet")

doc.add_heading("Quick start", level=1)
steps = [
    "Install Claude Code from https://claude.com/claude-code.",
    "Clone this repo and open it in Claude Code.",
    "In the Claude Code prompt, type: run token-shield-audit on this repo.",
    "To change the skill, edit .claude/skills/token-shield-audit/SKILL.md and open a pull request.",
]
for i, s in enumerate(steps, 1):
    doc.add_paragraph(f"{i}. {s}")

doc.add_heading("Where to read more", level=1)
refs = [
    "Claude Code docs: https://docs.claude.com/claude-code",
    "The skill itself: .claude/skills/token-shield-audit/SKILL.md",
    "Research behind the patterns: docs/playbook.md and docs/waste-patterns.md",
]
for r in refs:
    doc.add_paragraph(r, style="List Bullet")

here = os.path.dirname(os.path.abspath(__file__))
out = os.path.join(here, "tech-stack.docx")
doc.save(out)
print(f"Wrote {out}")

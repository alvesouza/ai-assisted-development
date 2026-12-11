# Plan: Beamer decks for units 01-07

Source of truth: syllabus research (copied to `.agent/notes/syllabus-research.md` by the
course agent) and the shared build spec (Slides section).

- One deck per unit: `Aula/class-NN/class-NN-<slug>.tex`, slugs fixed:
  01 how-llms-work, 02 prompting-specs, 03 coding-agent-anatomy, 04 tool-use-mcp,
  05 context-engineering, 06 agentic-workflows, 07 testing-ai-code.
- Frame order: title, where this sits, goals, motivation -> mechanism (TikZ) -> worked
  examples (Python + C#) -> pitfalls, lab brief (`Labs/lab-NN-<slug>/`), readings (chapters
  as confirmed in the syllabus file), self-check, summary. 18-28 frames.
- API facts checked against the bundled claude-api skill (Dec 2026): `count_tokens`,
  manual tool loop, `messages.parse`, sampling parameters removed on current models
  (API version 2026-10-21), effort parameter, prefill removed.
- Build: pdflatex twice, 0 overfull vbox, no overfull hbox > 20pt, `pdffonts` Type 1 + uni,
  delete aux files.

---
tags: [map, cross-reference]
date: 2026-12-11
---
# Study Guide

How to work through the 14 units with this project's slash commands. Order and readings:
[[Map/class-plan]]; programme: [[rules/99_course_program]]; course page: [[Aula/COURSE]].

## The weekly loop (every unit)

| Step | What | Command |
|---|---|---|
| 1. Preview | Read the rule file's goals and key concepts; skim the deck | open `rules/NN_*.md`, `Aula/class-NN/*.pdf` |
| 2. Read | Book chapters and web readings in the rule header | `/summarize Livros/<book>` for a chapter digest; `/convert` for a PDF/epub to Markdown |
| 3. Notes | Dense notes for the unit | `/notes rules/NN_<slug>.md` (builds from the deck when it exists) |
| 4. Lab | Do `Labs/lab-NN-<slug>/README.md`; commit transcripts; write the reflection without AI | `/lab`, `/lab-init` for the Python labs that are notebook-shaped (01, 11, 12); `dotnet` / `pytest` otherwise |
| 5. Check | Answer the self-check questions in the rule file without notes | — |
| 6. Practise | Quiz and exam-style list | `/quiz-gen rules/NN_<slug>.md` → `Simulados/`; `/exam-gen <unit topics>` (style: `rules/00_estilo_avaliacao.md`) |
| 7. Review | Grade and close gaps | `/exam-grade`, `/quiz-analyze` |
| 8. Listen | Narration or NotebookLM audio for commuting | `/speechify rules/NN_<slug>.md`; `/notebooklm Aula/class-NN/` |

`/lab`, `/lab-init` and `/lab-data` build Python/Jupyter projects only; the C# labs (08, 09, the C#
variant of 07) are built with the .NET SDK as described in [[Labs/README]].

## Unit-specific notes

- **01–02:** do Lab 01 before Lab 02 — the token and variance measurements set your expectations
  for how much a spec has to pin down.
- **03–04:** build the agent (Lab 03) before the MCP server (Lab 04), then connect the server to
  your own agent as well as to Claude Code. Unit 04 also covers *running* MCP servers day to day
  (`claude mcp add`, scopes, `.mcp.json`, `/mcp`, Inspector, `--strict-mcp-config`).
- **05–06:** Lab 05 makes a repo agent-ready; Lab 06 uses that repo. Unit 06 includes
  orchestrating several agents on a large project (decomposition by module, frozen contracts,
  one worktree per agent, per-agent MCP config, merge order) — run D of Lab 06.
- **07–10:** keep one C# service (Lab 08) and reuse it in Lab 09; red-team the Lab 04 server in
  Lab 10.
- **11–13:** the eval harness of Lab 11 is reused as a CI gate in Labs 12–13.
- **14:** start the capstone in week 10; it reuses everything above.

## Using this repo's own Claude Code setup as a lab

This project ships a working Claude Code configuration and the Efficient Token rule packs. Units
03–06 and 11 use them as live study material: read them, run them, measure them, and change them
only on your own branch. List them first: `ls .claude .claude/* rules rules/references tools`.

| Path | What it is | Unit |
|---|---|---|
| `.claude/agents/` (`planner`, `implementer`, `reviewer`, `scout`, `security-reviewer`, `perf-profiler`, `quant-validator`) | subagent definitions: `description` for routing, `tools` whitelist, `model` tier, system prompt | 03, 06 |
| `.claude/skills/*/SKILL.md` (`agentapp`, `agentforge`, `codebase`, `ctx`, `langpack`, `pr-review`, `route`, `rulesmith`, `secreview`) | skills: progressive disclosure; each points to a rule pack | 05 |
| `.claude/hooks/guard_context.py`, `check_generated.py` | PreToolUse gate (exit 2 blocks unscoped repo-wide search); PostToolUse warning on hand-edited generated files | 05 |
| `.claude/settings.json` | permissions (`allow` / `ask` / `deny`), env, hook wiring | 03, 05, 10 |
| `.claude/commands/*.md` | the study slash commands used in this guide | — |
| `rules/core.md` → `CLAUDE.md`, `AGENTS.md`, `.github/copilot-instructions.md` | tier-0 contract compiled by `python tools/sync_rules.py` (`--check` in CI) | 05 |
| `rules/INDEX.md`, `rules/PROFILES.md`, other packs (`context.md`, `agents.md`, `model-routing.md`, `testing.md`, `security.md`, `code-review.md`, …) | on-demand rule packs and the profile that activates them | 03–06 |
| `tools/token_report.py` | standing cost × turns of every agent-facing surface (`--all`, `--budget`, `--turns`) | 05, 11 |
| `tools/test_hooks.py`, `tools/profile.py`, `tools/detect_conventions.py` | hook tests; profile switching; convention inference | 05 |
| `.github/workflows/agent-governance.yml` | CI gates over rules, skills and generated files | 05, 11, 13 |

Suggested exercises:
1. **Unit 03:** for each agent in `.claude/agents/`, write its PEAS description and say what its
   `tools` line allows and forbids (Bash is still present on the read-only agents).
2. **Unit 04:** run `claude mcp list` here, then add your Lab 04 server at `local` scope and see
   it in `/mcp`.
3. **Unit 05:** run `python tools/token_report.py --all` and rank surfaces by token-turns; run
   `python tools/test_hooks.py`; audit the setup for references that do not resolve (Lab 05
   lists the ones found on 2026-12-11) and decide, per item, whether the fix is a file, a config
   change or a hook.
4. **Unit 06:** drive one Lab 06 feature with `planner` → `implementer` → `reviewer`, and route
   the reading to `scout`.
5. **Unit 11:** turn `tools/token_report.py` into an eval metric: compare task success and
   tokens with the full profile vs a reduced one (`tools/profile.py`), on the Lab 11 task set.

## NotebookLM

Confirm Settings → Output language = English before generating; upload `NotebookLM/sources/`;
run `/notebooklm Aula/` and paste each prompt file.

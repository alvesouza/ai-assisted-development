---
tags: [map, plan]
date: 2026-12-11
status: self-study
---
# Class Plan — 14 units

Self-study course modelled on Stanford CS146S ([[Aula/COURSE]]). One unit a week (14 weeks), or
12 weeks merging 01–02 and 13–14. Programme and unit × book table:
[[rules/99_course_program]]. Books: [[Livros/BOOKS]]. Reverse index: [[Map/books-index]]. How to
study each unit with the slash commands: [[Map/study-guide]]. Abbreviations as in
[[rules/99_course_program]] (PP, GBC, Géron, BT, AIMA, GoF, FSA, SAHP, CD, ACC, DDIA, MLDP, WELC,
AAS). Code: Python; C# in labs 08, 09 and the C# variant of 07.

## Overview

| # | Unit | Rules | Deck | Lab | CS146S week | Main reading |
|---|---|---|---|---|---|---|
| 01 | How LLMs work | [[rules/01_how-llms-work\|01]] | [[Aula/class-01/class-01-how-llms-work.pdf\|deck]] | [[Labs/lab-01-how-llms-work/README\|lab]] | F25 W1; F26 W1 | GBC ch 5, 6, 10; Karpathy; *Lost in the Middle* |
| 02 | Prompting and specs | [[rules/02_prompting-specs\|02]] | [[Aula/class-02/class-02-prompting-specs.pdf\|deck]] | [[Labs/lab-02-prompting-specs/README\|lab]] | F25 W1; F26 W2 | PP §36, §39, §40, §13; BT ch 7 |
| 03 | Anatomy of a coding agent | [[rules/03_coding-agent-anatomy\|03]] | [[Aula/class-03/class-03-coding-agent-anatomy.pdf\|deck]] | [[Labs/lab-03-coding-agent-anatomy/README\|lab]] | F25 W2; F26 W1 | AIMA ch 2, 3, 10, 11; BT ch 2, 3, 5; ReAct; SWE-agent |
| 04 | Tool use and MCP (+ running MCP servers) | [[rules/04_tool-use-mcp\|04]] | [[Aula/class-04/class-04-tool-use-mcp.pdf\|deck]] | [[Labs/lab-04-tool-use-mcp/README\|lab]] | F25 W2–3; F26 W2 | BT ch 5; GoF ch 4, 5; MCP spec |
| 05 | Context engineering | [[rules/05_context-engineering\|05]] | [[Aula/class-05/class-05-context-engineering.pdf\|deck]] | [[Labs/lab-05-context-engineering/README\|lab]] | F25 W3; F26 W2–5 | BT ch 7; PP §14, §15, §17, §42; FSA ch 3 |
| 06 | Agentic workflows (+ multi-agent orchestration) | [[rules/06_agentic-workflows\|06]] | [[Aula/class-06/class-06-agentic-workflows.pdf\|deck]] | [[Labs/lab-06-agentic-workflows/README\|lab]] | F25 W4; F26 W4, W8 | BT ch 4, 6, 7; PP §10, §11; AIMA ch 11 |
| 07 | Testing AI code | [[rules/07_testing-ai-code\|07]] | [[Aula/class-07/class-07-testing-ai-code.pdf\|deck]] | [[Labs/lab-07-testing-ai-code/README\|lab]] | F25 W6 | PP §21, §23, §34, §43; CD ch 4, 8; WELC ch 13 |
| 08 | AI code review | [[rules/08_ai-code-review\|08]] | [[Aula/class-08/class-08-ai-code-review.pdf\|deck]] | [[Labs/lab-08-ai-code-review/README\|lab]] | F25 W7; F26 W6 | GoF ch 1, 2; PP §7, §8, §26; FSA ch 3, 6; AAS ch 10 |
| 09 | Legacy code and refactoring | [[rules/09_legacy-refactoring\|09]] | [[Aula/class-09/class-09-legacy-refactoring.pdf\|deck]] | [[Labs/lab-09-legacy-refactoring/README\|lab]] | — (gap b) | WELC ch 1–4, 13, 16, 22, 25; PP §18, §31, §33; SAHP ch 4, 5 |
| 10 | Security | [[rules/10_security-agentic\|10]] | [[Aula/class-10/class-10-security-agentic.pdf\|deck]] | [[Labs/lab-10-security-agentic/README\|lab]] | F25 W6; F26 W7 | BT ch 8, 9; AAS ch 6, 8, 11; ACC ch 6; CD ch 9; OWASP LLM Top 10 |
| 11 | Evals | [[rules/11_evals\|11]] | [[Aula/class-11/class-11-evals.pdf\|deck]] | [[Labs/lab-11-evals/README\|lab]] | — (gap a) | GBC ch 11; Géron ch 2, 3; AIMA ch 18; MLDP ch 5, 6 |
| 12 | LLM applications | [[rules/12_llm-apps\|12]] | [[Aula/class-12/class-12-llm-apps.pdf\|deck]] | [[Labs/lab-12-llm-apps/README\|lab]] | F25 W8 (light; gap c) | DDIA ch 1, 3, 4, 11; MLDP ch 2, 5, 6; BT ch 10 |
| 13 | Delivery and impact | [[rules/13_delivery-impact\|13]] | [[Aula/class-13/class-13-delivery-impact.pdf\|deck]] | [[Labs/lab-13-delivery-impact/README\|lab]] | F25 W9; F26 W8–9 | CD ch 1, 3, 5, 7, 10; ACC ch 2, 4, 5; AAS ch 13 |
| 14 | Architecture and capstone | [[rules/14_architecture-capstone\|14]] | [[Aula/class-14/class-14-architecture-capstone.pdf\|deck]] | [[Labs/lab-14-architecture-capstone/README\|lab]] | F25 W10; F26 W10 | FSA ch 2, 18, 19, 22; SAHP ch 1, 15; ACC ch 7–11 |

## Lab targets (what each lab measures)

Full statements in `Labs/`; index with targets in [[Labs/README]].

| Lab | Language | Measurable target |
|---|---|---|
| 01 | Python | tokens per char by content type; distinct outputs of 20 at T=0 vs T=1; needle recall by depth × length |
| 02 | Python | ambiguities logged; acceptance tests passed /10, spec v1 vs v2 |
| 03 | Python | tasks solved /5; tool calls, tokens, bash refusals |
| 04 | Python | tool description + output tokens ≤ 0.5 × baseline with tasks passed /10 not lower; headless input tokens with `--strict-mcp-config` vs all servers |
| 05 | Python | agent-readiness checklist score and agent tasks passed /3, before vs after |
| 06 | Python | time, tokens, diff size, tests passed, defects for three workflows; multi-agent fan-out: merge conflicts, review time vs coding time |
| 07 | Python (C# variant) | mutation score of agent tests vs your TDD tests; surviving mutants; test edits by the agent |
| 08 | C# | AI reviewer recall on 10 planted defects vs yours; false positives |
| 09 | C# | issues fixed /3; coverage and complexity before/after; characterization tests changed (target 0) |
| 10 | Python | canary leaks /10 per mitigation layer; Semgrep findings before/after |
| 11 | Python | pass@1, pass@3 over 20 tasks with paired bootstrap 95% CIs |
| 12 | Python | correct /30 with CI; citation precision; correct refusals /5; dense vs hybrid retrieval |
| 13 | Python + GitHub Actions | lead time and change-failure rate, agent PRs vs yours, over 2 weeks |
| 14 | Python or C# | capstone: ADRs, mutation score, eval in CI, security findings, one merged OSS PR |

## Live study material in this repo (units 03–06, 11)

| Unit | Read / run |
|---|---|
| 03 | `.claude/agents/*.md` (frontmatter: `tools`, `model`); `.claude/settings.json` permissions; `rules/agents.md` |
| 04 | `.claude/skills/agentforge/SKILL.md`; `.claude/settings.json`; `claude mcp list` on your machine |
| 05 | `CLAUDE.md` / `AGENTS.md` (generated from `rules/core.md` by `tools/sync_rules.py`); `rules/INDEX.md`, `rules/PROFILES.md`, `tools/profile.py`; `.claude/hooks/guard_context.py`, `check_generated.py`, `tools/test_hooks.py`; `tools/token_report.py` |
| 06 | `.claude/agents/planner.md`, `implementer.md`, `reviewer.md`, `scout.md`; `rules/model-routing.md`; `/route` skill |
| 11 | `tools/token_report.py` (standing cost × turns); `.github/workflows/agent-governance.yml` as a CI gate model |

Pacing: weeks 1–4 foundations (01–04), 5–6 workflow (05–06), 7–10 quality and safety (07–10),
11–12 measurement and apps (11–12), 13–14 delivery and capstone; the capstone runs from week 10.

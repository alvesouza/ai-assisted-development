# Lab 05 - Make a repository agent-ready

> **Unit rule file** - `rules/05_context-engineering.md`
> **Deck** - `Aula/class-05/class-05-context-engineering.pdf`
> **Language** - Python (the target repo may be any language)
> **Model-course link** - CS146S Fall 2026 Weeks 4–5 (*Customizing Your Agent and Repository*; *Agent-Ready Codebases*). No per-week assignment link is published for 2026.

## Goal

Audit a working agent setup (this repo's), then make one of your own repositories
agent-ready: instruction file, a hook that runs lint and tests, one skill for a recurring
workflow, and a readiness score before and after.

## Setup

- Hardware: any laptop. OS: any, Python 3.11+ for this repo's tools.
- Claude Code installed; `ANTHROPIC_API_KEY` in `.env` only if you run
  `tools/token_report.py` with exact counts (it falls back to an estimate without it).
- Data: one real repo of your own with tests, plus this repo.
- Cost: low; most of the lab is reading and editing configuration.

## Tasks

**A. Audit this repo's setup (read-only; fix things only on your own branch or fork).**
1. `ls .claude .claude/agents .claude/skills .claude/hooks rules tools`. Read
   `CLAUDE.md` (tier 0), `rules/core.md`, `rules/context.md`, `rules/INDEX.md`,
   `rules/PROFILES.md`, `.claude/settings.json`.
2. Measure the standing cost: `python tools/token_report.py` and
   `python tools/token_report.py --all`. Record tier-0 tokens and the cost of each pack
   and skill.
3. Run the checks: `python tools/test_hooks.py`, `python tools/sync_rules.py --check`,
   `python tools/profile.py status`. Record each exit code.
4. Find the dangling references. These were present when this lab was written; confirm
   each with `ls` and explain its effect on a session or on CI:
   - `.claude/settings.json` registers a SessionStart hook
     `python .claude/hooks/session_start.py`, but that file does not exist.
   - Several skills (`.claude/skills/{ctx,route,agentforge,rulesmith}/SKILL.md`) cite
     `docs/0x-*.md`, but there is no `docs/` directory.
   - `.github/workflows/agent-governance.yml` runs `python tools/lint_refs.py`, which
     does not exist.
   - `rules/INDEX.md` lists packs (for example `planning.md`, `performance.md`) that are
     not in `rules/`.
5. Explain how `.claude/hooks/check_generated.py` protects generated files and why
   `CLAUDE.md` must be edited through `rules/` plus `tools/sync_rules.py`.

**B. Your repo.**
6. Write a readiness checklist (`CHECKLIST.md`, 10–15 yes/no items: build command
   documented, tests run in under a stated time, lint configured, instruction file present
   and short, secrets excluded, module map, ...). Score your repo: baseline.
7. Write `CLAUDE.md` and/or `AGENTS.md` for it (keep it short; link out for detail).
8. Add a hook (pre-commit or Claude Code Stop/PostToolUse) that runs lint and tests.
9. Write one skill (`SKILL.md`) for a workflow you repeat.
10. Rescore. Then give an agent the same 3 small tasks before and after (use a git
    worktree of the baseline commit) and record whether each passes.

## Measurable target

| Quantity | Before | After |
|---|---|---|
| Checklist score (items met / total) | measure it | measure it |
| Instruction-file standing tokens | measure it | measure it |
| Agent tasks passed (out of 3) | measure it | measure it |
| Dangling references found in this repo (part A) | count them | — |

## Deliverable

`Labs/lab-05-context-engineering/`: `AUDIT.md` (part A, with command outputs and exit
codes), `CHECKLIST.md`, copies or links of the instruction file, hook and skill you added,
`RESULTS.md`, `transcript/`, `REFLECTION.md` (300 words, without AI).

## Readings

- Biswas & Talukdar, *Building Agentic AI Systems*: ch 7 (agent memory architecture and context management).
- Hunt & Thomas, *The Pragmatic Programmer*: ch 3 *The Basic Tools* (§14 The Power of Plain Text, §15 Shell Games, §17 Source Code Control); ch 8 §42 Ubiquitous Automation.
- Richards & Ford, *Fundamentals of Software Architecture*: ch 3 (Modularity).
- Anthropic, *Effective context engineering for AI agents* https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents
- Anthropic, *Equipping agents for the real world with Agent Skills* https://www.anthropic.com/engineering/equipping-agents-for-the-real-world-with-agent-skills
- Claude Code docs: memory https://code.claude.com/docs/en/memory · skills https://code.claude.com/docs/en/skills · hooks https://code.claude.com/docs/en/hooks
- AGENTS.md https://agents.md · HumanLayer ACE-FCA https://github.com/humanlayer/advanced-context-engineering-for-coding-agents/blob/main/ace-fca.md
- *How Long Contexts Fail* https://www.dbreunig.com/2025/06/22/how-contexts-fail-and-how-to-fix-them.html

## Standing rules (Brown Agentic Studio)

- Commit the agent transcript of every AI-assisted session in `transcript/`.
- Write `REFLECTION.md` (300 words) without AI help.
- The agent's tests pass your review before its code does.

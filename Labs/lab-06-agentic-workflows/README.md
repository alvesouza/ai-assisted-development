# Lab 06 - One feature, three workflows

> **Unit rule file** - `rules/06_agentic-workflows.md`
> **Deck** - `Aula/class-06/class-06-agentic-workflows.pdf`
> **Language** - Python
> **Model-course link** - CS146S Fall 2025 Week 4 assignment *Coding with Claude Code* https://github.com/mihail911/modern-software-dev-assignments/blob/master/week4/assignment.md

## Goal

Complete the CS146S Claude Code assignment, then build the same feature three ways and
compare them on numbers, not impressions: a single session, plan-then-execute, and a
planner + implementer + reviewer subagent pipeline using this repo's own subagents.

## Setup

- Hardware: any laptop. OS: any, Python 3.11+, git (for worktrees).
- Claude Code; `ANTHROPIC_API_KEY` in `.env` if you use the API directly. Never commit it.
- Data: a Python repo of your own with a test suite, and one feature request written as a
  short issue (`FEATURE.md`) with acceptance tests you write first.
- Cost: three full builds of the same feature; the subagent run costs the most. Record
  tokens from the session cost report (`/cost` or the usage summary).

## Tasks

1. Complete the CS146S week4 assignment as written.
2. Read the subagents this repo ships: `.claude/agents/planner.md` (writes
   `.agent/plans/<slug>.md`, no code), `.claude/agents/implementer.md` (executes a plan
   step by step), `.claude/agents/reviewer.md` (read-only; findings with file:line,
   severity, confidence). Note their `tools:` and `model:` lines and `rules/agents.md`.
3. Copy the three subagent files into your repo's `.claude/agents/` (adapt paths).
4. Create three git worktrees from the same commit (`git worktree add ../wt-single`, etc.).
5. Run A, single session: give the issue, let the agent work to done.
6. Run B, plan-then-execute: plan mode (or a written plan you approve), then implement.
7. Run C, subagents: planner -> you approve the plan -> implementer -> reviewer -> fix.
8. For each run, record wall time, tokens, diff size (`git diff --stat`), your acceptance
   tests passed, and defects you find in review afterwards (each with a one-line note).
9. Run D, orchestrated fan-out on a larger change (follow `rules/06_agentic-workflows.md`,
   "Orchestrating several agents on a large project"): pick a change that spans 3–4 modules.
   a. Write `ORCHESTRATION.md`: one item per agent with goal, files owned, files read-only,
      frozen interface, check command. No two items may own the same file.
   b. Land the shared contracts (types, schemas, fixtures) on main yourself first.
   c. Start one agent per item in its own worktree (`claude -w <item>`, or `claude --bg` and
      `claude agents` / `claude attach` to supervise), each with only the MCP servers its item
      needs (`--mcp-config ... --strict-mcp-config`) and a budget.
   d. Merge in dependency order; after each merge rebase the others and re-run their checks.
      Run the reviewer subagent on each branch before you approve it.

## Measurable target

| Quantity | A single | B plan-then-execute | C subagents |
|---|---|---|---|
| Wall time (min) | measure it | measure it | measure it |
| Tokens (in / out) | measure it | measure it | measure it |
| Diff size (lines added / removed) | measure it | measure it | measure it |
| Acceptance tests passed / total | measure it | measure it | measure it |
| Defects found in your review | measure it | measure it | measure it |

Run D (fan-out): report the number of agents, wall time to all branches merged, total tokens,
merge conflicts (count and files), contract changes needed after fan-out, and your review
time vs the agents' coding time. Compare its wall time with doing the same change as run B.

One feature is one sample: state that limitation. Results depend on feature size, model
and your approval latency.

## Deliverable

`Labs/lab-06-agentic-workflows/`: `week4/` (assignment work), `FEATURE.md`, the plan file
from run C, `ORCHESTRATION.md` and merge log from run D, the diffs (`diffs/A.patch`, `B.patch`, `C.patch`, one per run-D branch), `RESULTS.md`,
`transcript/` (all three runs), `REFLECTION.md` (300 words, without AI).

## Readings

- Biswas & Talukdar, *Building Agentic AI Systems*: ch 4 (Reflection and Introspection), ch 6 (Exploring the Coordinator, Worker, and Delegator Approach), ch 7 (sequential and parallel processing).
- Hunt & Thomas, *The Pragmatic Programmer*: ch 2 §10 Tracer Bullets, §11 Prototypes and Post-it Notes.
- Russell & Norvig, *AIMA* 3rd ed.: ch 11 (Planning and Acting in the Real World).
- Anthropic, *Claude Code best practices* https://www.anthropic.com/engineering/claude-code-best-practices
- Anthropic, *How we built our multi-agent research system* https://www.anthropic.com/engineering/multi-agent-research-system
- Anthropic, *Effective harnesses for long-running agents* https://www.anthropic.com/engineering/effective-harnesses-for-long-running-agents
- Claude Code subagents https://code.claude.com/docs/en/sub-agents · common workflows https://code.claude.com/docs/en/common-workflows
- Reflexion https://arxiv.org/abs/2303.11366 · *LLMs Cannot Self-Correct Reasoning Yet* https://arxiv.org/abs/2310.01798
- Stripe Minions https://stripe.dev/blog/minions-stripes-one-shot-end-to-end-coding-agents · Spotify background agent https://engineering.atspotify.com/2025/11/spotifys-background-coding-agent-part-1

## Standing rules (Brown Agentic Studio)

- Commit the agent transcript of every AI-assisted session in `transcript/`.
- Write `REFLECTION.md` (300 words) without AI help.
- The agent's tests pass your review before its code does.

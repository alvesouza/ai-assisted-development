# Unit 06 - Agentic workflows: autonomy, planning and multi-agent work

> **Class** - 06 (deck: Aula/class-06/class-06-agentic-workflows.pdf; lab: Labs/lab-06-agentic-workflows/)
> **Main book** - Biswas & Talukdar (2025) ch 4 Reflection and Introspection, ch 6 Exploring the Coordinator, Worker, and Delegator Approach, ch 7 Effective Agentic System Design Techniques (sequential and parallel processing)
> **Other refs** - Berryman & Ziegler, *Prompt Engineering for LLMs* (2024) Ch. 9 LLM Workflows (tasks, assembling the workflow, roles and delegation); Huyen, *AI Engineering: Building Applications with Foundation Models* (2025) Ch. 6 RAG and Agents (Planning: plan generation, reflection and error correction, tool selection; agent failure modes); Hunt & Thomas, *The Pragmatic Programmer* ch 2 §10 Tracer Bullets, §11 Prototypes and Post-it Notes; Russell & Norvig, *AIMA* (3rd ed.) ch 11 Planning and Acting in the Real World; Richards & Ford, *Fundamentals of Software Architecture* ch 3 Modularity (decomposing work for parallel agents); Anthropic, *Claude Code best practices* <https://www.anthropic.com/engineering/claude-code-best-practices>; *How we built our multi-agent research system* <https://www.anthropic.com/engineering/multi-agent-research-system>; *Effective harnesses for long-running agents* <https://www.anthropic.com/engineering/effective-harnesses-for-long-running-agents>; Claude Code subagents <https://code.claude.com/docs/en/sub-agents> and common workflows <https://code.claude.com/docs/en/common-workflows>; Shinn et al., Reflexion <https://arxiv.org/abs/2303.11366>; Huang et al., *Large Language Models Cannot Self-Correct Reasoning Yet* <https://arxiv.org/abs/2310.01798>; Stripe Minions <https://stripe.dev/blog/minions-stripes-one-shot-end-to-end-coding-agents>; Spotify background coding agent <https://engineering.atspotify.com/2025/11/spotifys-background-coding-agent-part-1>
> **Model course** - Stanford CS146S F25 Wk 4 ("How to be an agent manager"; assignment *Coding with Claude Code*); F26 Wk 4 (subagent patterns: planner/implementer/reviewer) and Wk 8 (background agents, fleets, issue-to-PR)

---
## Learning goals

1. Run a research → plan → implement → test loop and say what artefact each phase produces.
2. Choose an autonomy level for a task from its risk, reversibility and verifiability.
3. Use subagents (planner / implementer / reviewer / scout) and know when delegation costs more
   than it saves.
4. Run parallel agents safely with git worktrees, and background/headless agents with budgets.
5. Use reflection and self-correction with external feedback, and explain why self-correction
   without feedback is unreliable.
6. Compare workflows on time, tokens, diff size and defects (Lab 06).

## Key concepts

**Explore → plan → code → commit** (*Claude Code best practices*). Ask the agent to read the
relevant code without writing; then to write a plan (thinking budget up); review the plan; then
implement and verify against tests; then commit and open a PR. Skipping explore/plan is the
most common reason an agent solves the wrong problem. Variants: TDD (write tests, confirm they
fail, commit them, then implement without touching them — Unit 07); visual iteration against a
screenshot target.

**Plans as artefacts.** A plan is a file (`.agent/plans/<slug>.md` in this repo, `rules/core.md`
#3) with steps, the files each step touches and the check that proves it. It survives context
resets and is reviewed like code. AIMA ch 11's lesson carries over: plans fail on contact with
the world, so each step ends with a check (*execution monitoring*) and a replan if it fails.

**Tracer bullets vs prototypes** (§10, §11). A tracer bullet is thin, end-to-end and *kept*: it
proves the architecture and gets refined. A prototype is throwaway and explores one risk. With
agents, prototypes are nearly free; the discipline is to label them and delete them, and to grow
the tracer bullet in small verified increments.

**Autonomy levels.** From least to most: suggest (you apply); edit with approval per change;
auto-accept edits, approve shell commands; fully autonomous inside a sandbox with a budget;
background agent opening a PR for review. Raise autonomy only as fast as verification allows:
a task with a strong automated check (tests, type checker, eval) tolerates more autonomy than one
judged by taste. Irreversible actions (push, deploy, delete, send) stay behind a human gate.

**Subagents** (Biswas ch 6: coordinator, worker, delegator). A coordinator splits work; workers
run in fresh contexts with a scoped toolset and return a short result. Benefits: context
isolation, parallelism, cheaper models for reading. Costs: each subagent re-reads context, loses
the coordinator's implicit knowledge, and its summary can drop the one detail that mattered.
Rules of thumb (`rules/agents.md`): start with a roster of one (#7); delegated tasks must be
self-contained (#10); one level of nesting (#19); keep verification in the main loop (#12); no
delegation for work a handful of tool calls finishes (#17).

**Multi-agent research system** (Anthropic). An orchestrator plans, spawns parallel workers with
explicit objectives and output formats, and synthesizes. It helps breadth-first tasks with
independent sub-questions; the post reports that it uses many more tokens than a single agent,
so it pays only when the task is valuable and parallelizable. Coding tasks with tightly coupled
edits parallelize poorly.

**Parallel and background agents.** `git worktree add ../repo-feat-x feat-x` gives each agent
its own checkout, so parallel sessions do not overwrite each other. Headless mode (`claude -p
"<task>"` with an allowed-tools list and output format) runs an agent in scripts and CI.
Background agents (Stripe *Minions*, Spotify's fleet, Open SWE) take a ticket, work in a cloud
sandbox and open a PR; humans review PRs, not keystrokes. Long-running harnesses keep a progress
file, a feature list and git history so a fresh session can resume (*Effective harnesses*).

**Orchestrating several agents on a large project.** The bottleneck is not how many agents
run but how cleanly the work splits and how fast you can verify and merge it.
1. *Decompose along module boundaries* (FSA ch 3, Unit 05): one work item = one module or one
   vertical slice whose files do not overlap with another item's. Write the split as a plan file
   with, per item: goal, files it owns, files it may read, the interface it must not change, and
   its check command. Overlapping file sets mean sequential work, not parallel.
2. *Fix the contracts first.* Before fan-out, one session (or you) lands the shared interfaces,
   types, schemas and test fixtures on the main branch. Parallel agents then code against frozen
   contracts; a contract change goes back through the coordinator.
3. *One worktree and branch per agent*: `claude -w feat-parser` (or `git worktree add`), each
   with its own `CLAUDE.md`-visible plan item. Interactive sessions in separate terminals, or
   background ones (`claude --bg`, listed by `claude agents`, opened with `claude attach`).
4. *Scope each agent's tools*: a subagent definition (`.claude/agents/*.md`) or `--agents` JSON
   with a tool whitelist and model tier; per-session MCP servers with `--mcp-config ...
   --strict-mcp-config` (Unit 04), so the DB-migration agent gets the database server and the UI
   agent gets the browser server, and neither pays for the other's tool definitions.
5. *Coordinator stays thin*: it owns the plan, hands out self-contained items, reads short
   results, and keeps verification (`rules/agents.md` #10, #12). It does not re-read workers'
   files.
6. *Integrate continuously*: each branch passes the full test suite and lint before it merges;
   merge in dependency order; rebase the rest after each merge and re-run their checks. A
   reviewer subagent or `/pr-review` runs on each PR, a human approves.
7. *Budget and stop*: per-agent step and cost caps (`--max-budget-usd` with `-p`), a wall-clock
   limit, and a rule that a blocked agent writes its blocker to the plan file and stops instead of
   improvising outside its file set.
Signs it is not paying off: merge conflicts in most PRs, agents waiting on each other's
interfaces, review queue longer than the coding time. Then cut the number of parallel agents.

**Reflection** (Biswas ch 4; Reflexion). The agent critiques its own output and retries with
the critique in memory. Reflexion's gains come with an external signal (test results, environment
reward). Huang et al. find that intrinsic self-correction — asking the model to check its own
reasoning with no new information — does not reliably improve and can degrade answers. Corollary:
build loops around *external* feedback (compilers, tests, linters, evals), and do not prompt
"double-check your work" as a substitute (`rules/agents.md` #20).

**Live material in this repo.** `.claude/agents/planner.md` (writes only the plan file, model
tier `opus`), `implementer.md` (executes an accepted plan step by step, `sonnet`),
`reviewer.md` (read-only review), `scout.md` (read-only search on `haiku`, returns `file:line`
references). Together they are the planner → implementer → reviewer pattern of CS146S F26 Wk 4.
`rules/model-routing.md` explains the tier choice; the `/route` skill applies it.

## Common pitfalls

- Letting the agent implement before you have read and agreed its plan.
- Parallel agents in one working tree, overwriting each other's edits.
- Spawning a subagent to "review" with the same context and blind spots as the author.
- A background agent with network access, write tokens and no budget or step cap.
- Measuring a workflow by how fast code appeared rather than by time to an accepted, green PR.
- Reflection loops with no new evidence, which polish confident wrong answers.

## Code patterns

Headless agent in a script (one task per worktree, bounded tools, JSON result):

```python
import json, subprocess

def run_agent(task: str, worktree: str) -> dict:
    """Run Claude Code headless in `worktree`; returns the parsed JSON result."""
    r = subprocess.run(
        ["claude", "-p", task, "--output-format", "json",
         "--allowedTools", "Read,Grep,Glob,Edit,Bash(pytest *)"],
        cwd=worktree, capture_output=True, text=True, timeout=1800)
    return json.loads(r.stdout)
```

Lab 06 comparison record (one row per run):

```python
from dataclasses import dataclass

@dataclass
class Run:
    workflow: str           # "single", "plan-then-execute", "planner+implementer+reviewer"
    wall_min: float
    tokens_in: int
    tokens_out: int
    diff_lines: int         # from `git diff --shortstat`
    defects_found_after: int
```

## Self-check questions

1. What artefact does each phase of explore → plan → code → commit produce, and who reviews it?
2. Give a task where full autonomy is acceptable and one where it is not. What decides it?
3. When does a subagent cost more than it saves? Give two concrete signs.
4. Why do parallel agents need separate worktrees, and what still conflicts at merge time?
5. What does Reflexion use that intrinsic self-correction lacks?
6. Contrast a tracer bullet and a prototype when an agent writes both.
7. In `.claude/agents/`, why is the scout on a smaller model than the planner?
8. You want four agents to build a feature that touches the API, the database schema, a worker
   and the UI. What do you land on main before starting them, and how do you assign files?
9. Name three signals that running more agents in parallel has stopped paying off.

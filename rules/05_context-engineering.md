# Unit 05 - Context engineering and agent-ready repositories

> **Class** - 05 (deck: Aula/class-05/class-05-context-engineering.pdf; lab: Labs/lab-05-context-engineering/)
> **Main book** - Biswas & Talukdar (2025) ch 7 Effective Agentic System Design Techniques (agent memory architecture and context management)
> **Other refs** - Berryman & Ziegler, *Prompt Engineering for LLMs* (2024) Ch. 5 Prompt Content (static and dynamic content, summarization), Ch. 6 Assembling the Prompt (position, importance, dependency, elastic snippets); Huyen, *AI Engineering: Building Applications with Foundation Models* (2025) Ch. 5 Prompt Engineering (Context Length and Context Efficiency), Ch. 6 RAG and Agents (RAG, Memory); Hunt & Thomas, *The Pragmatic Programmer* ch 3 The Basic Tools (§14 The Power of Plain Text, §15 Shell Games, §17 Source Code Control), ch 8 §42 Ubiquitous Automation; Richards & Ford, *Fundamentals of Software Architecture* ch 3 Modularity; Anthropic, *Effective context engineering for AI agents* <https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents>; *Equipping agents for the real world with Agent Skills* <https://www.anthropic.com/engineering/equipping-agents-for-the-real-world-with-agent-skills>; Claude Code docs: memory <https://code.claude.com/docs/en/memory>, skills <https://code.claude.com/docs/en/skills>, hooks <https://code.claude.com/docs/en/hooks>; AGENTS.md <https://agents.md>; HumanLayer ACE-FCA <https://github.com/humanlayer/advanced-context-engineering-for-coding-agents/blob/main/ace-fca.md>; Breunig, *How Long Contexts Fail* <https://www.dbreunig.com/2025/06/22/how-contexts-fail-and-how-to-fix-them.html>; *The Context Tax: When to Compact* <https://langwatch.ai/blog/context-tax-when-to-compact>
> **Model course** - Stanford CS146S F25 Wk 3 ("From first prompt to optimal IDE setup"); F26 Wk 2 (advanced context engineering), Wk 3 (agent skills), Wk 4 (CLAUDE.md vs AGENTS.md, hooks, subagents), Wk 5 (agent-ready codebases)

---
## Learning goals

1. Treat the context window as a budget: name what fills it and what each item costs per turn.
2. Diagnose context failures (poisoning, distraction, confusion, clash, rot) from a transcript.
3. Use compaction, structured notes, subagents and just-in-time retrieval to keep context small.
4. Write a CLAUDE.md / AGENTS.md that is short, true and checkable; move detail to on-demand files.
5. Use skills (progressive disclosure), hooks (deterministic gates) and rules (judgment) for what
   each is good at.
6. Score a repository's agent readiness and raise it: structure, docs, fast tests, checks.

## Key concepts

**Context engineering** (Anthropic): curating the smallest set of high-signal tokens that makes
the desired behaviour likely. Prompt engineering is about the instruction; context engineering
is about *everything* in the window across many turns: system prompt, tools, memory files,
retrieved files, tool outputs, history.

**Standing cost × turns.** A token that sits in the prefix is paid on every turn. A 3,000-token
memory file over a 50-turn session is $3{,}000\times 50=150{,}000$ token-turns before any code is
read (`tools/token_report.py` docstring). Prompt caching discounts a stable prefix but is a
prefix match: one changed byte early invalidates everything after it (`rules/context.md` #14).

**How long contexts fail** (Breunig): *poisoning* (a hallucination enters the context and is
re-cited), *distraction* (the model over-weights accumulated history instead of its training),
*confusion* (irrelevant tools or text influence the answer), *clash* (contradictory information
from different turns). Chroma's *Context Rot* shows degradation with length even on easy tasks.

**Techniques.**
- *Just-in-time retrieval*: keep paths and queries, not contents; load a file slice when needed
  (`rules/context.md` #2, #6). Retrieval ladder: graph query → symbol lookup → structural search
  → ripgrep → file slice → whole file (`rules/core.md` #1).
- *Compaction*: summarize the conversation and restart from the summary. Do it at a task
  boundary (tests green), not under pressure (`rules/context.md` #8). ACE-FCA's *frequent
  intentional compaction*: research → write findings to a file → fresh context → plan → fresh
  context → implement, keeping utilization deliberately low.
- *Structured notes*: persist findings to files (`.agent/notes/`), not to the transcript.
- *Subagents*: delegate fan-out reading; the subagent returns a short report, the files never
  enter the main context (`rules/context.md` #10, `rules/agents.md` #2).
- *Progressive disclosure*: load a one-line description always, the body on demand, and linked
  files only if needed. Agent Skills do exactly this: `name` + `description` in the frontmatter
  are always in context, `SKILL.md` loads when relevant, scripts and references load on demand.

**Memory files.** CLAUDE.md (Claude Code; user-level and project-level files, imports with
`@path`) and AGENTS.md (cross-tool convention) are appended to the system prompt every session.
Good ones: short; commands to build, test and lint; conventions the code does not show; where
detail lives; nothing the agent can infer from the code. Every line must be true and should be
checkable. Treat them as code: reviewed, versioned, pruned.

**Hooks vs rules.** A rule is a suggestion the model can rationalize past; a hook is code the
harness runs on an event (PreToolUse, PostToolUse, SessionStart, Stop, …). A PreToolUse hook that
exits with code 2 blocks the call and its stderr is shown to the model. "Hooks for invariants,
prompts for judgment" (`rules/agents.md` #13): lint/test gates, forbidden paths and generated-file
guards are hooks; design taste is a rule.

**Agent-ready repository** (CS146S F26 Wk 5). Checklist to score 0–2 each: one-command build;
one-command fast test run with clear output; lint/format/type check runnable locally; memory file
with commands and conventions; module boundaries that let a change stay local (FSA ch 3:
cohesion, coupling, connascence); plain-text docs and configs (§14); scriptable everything (§15,
§42 *Ubiquitous Automation*); everything in version control (§17); CI that runs the same checks.

**Live material: this repo's own setup.** It is a tiered context system you can measure:
- Tier 0: `CLAUDE.md` / `AGENTS.md`, generated from `rules/core.md` by `tools/sync_rules.py`
  (`--check` exits 1 when stale); budget enforced by `python tools/token_report.py --budget`.
- Tier 1/2: rule packs in `rules/` (index `rules/INDEX.md`; long-form `rules/references/`),
  loaded on demand; `rules/PROFILES.md` + `tools/profile.py` choose which packs and skills are
  active, because each active skill's description costs context permanently.
- Skills: `.claude/skills/*/SKILL.md` (e.g. `ctx`, `route`, `rulesmith`), each pointing to a pack.
- Hooks: `.claude/hooks/guard_context.py` (PreToolUse on Bash: blocks unscoped recursive search,
  exit 2) and `.claude/hooks/check_generated.py` (PostToolUse on Edit/Write: warns when a
  generated file is hand-edited); tests in `tools/test_hooks.py`; wiring in `.claude/settings.json`.
- Conventions: `tools/detect_conventions.py` writes `.agent/conventions.md`.
Lab 05 audits this setup for references that do not resolve.

## Common pitfalls

- A memory file that grows by accretion into thousands of tokens of stale advice.
- Pasting whole files or logs "for context" instead of paths and the relevant lines.
- Compacting mid-debugging, so the summary loses the hypothesis being tested.
- Many always-on skills or MCP servers whose descriptions crowd the context.
- A rule that should be a hook ("always run the tests") and is skipped when the model is busy.
- Instructions that contradict the code (the memory file says pytest, the repo uses unittest):
  a built-in context clash.
- Volatile content (dates, session ids) at the top of a prompt, breaking cache reuse.

## Code patterns

Stop hook that refuses to end the turn while tests fail (Claude Code hook contract: JSON on
stdin; exit 2 blocks, stderr goes to the model):

```python
#!/usr/bin/env python3
import json, subprocess, sys
payload = json.load(sys.stdin)
if payload.get("stop_hook_active"):          # avoid an infinite stop loop
    sys.exit(0)
r = subprocess.run(["pytest", "-q", "-x"], capture_output=True, text=True)
if r.returncode != 0:
    print("Tests fail; fix before finishing:\n" + r.stdout[-2000:], file=sys.stderr)
    sys.exit(2)
```

Skill skeleton (`.claude/skills/release-notes/SKILL.md`):

```markdown
---
name: release-notes
description: Draft release notes from merged PRs since the last tag. Use when asked for
  release notes or a changelog entry.
---
1. Run `git describe --tags --abbrev=0`, then `gh pr list --state merged --search "merged:>DATE"`.
2. Group by label; one line per PR; link the PR number. Template: `templates/notes.md`.
```

## Self-check questions

1. Compute the token-turns of a 1,200-token memory file over a 40-turn session. What changes
   with prompt caching, and what breaks the cache?
2. Name the four context failures in *How Long Contexts Fail* and one symptom of each.
3. Why does ACE-FCA compact *intentionally* between research, plan and implement?
4. What exactly is in context before a skill is used, and what loads when it is used?
5. Give one rule that should be a hook and one that must stay a prompt rule. Why?
6. In this repo, which file is the source of truth for `CLAUDE.md`, and what fails in CI if
   they drift?
7. Score a repo you know on the agent-readiness checklist. Which single fix raises it most?

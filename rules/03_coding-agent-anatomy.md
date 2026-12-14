# Unit 03 - Anatomy of a coding agent

> **Class** - 03 (deck: Aula/class-03/class-03-coding-agent-anatomy.pdf; lab: Labs/lab-03-coding-agent-anatomy/)
> **Main book** - Russell & Norvig, *Artificial Intelligence: A Modern Approach* (3rd ed., 2010): ch 2 Intelligent Agents, ch 3 Solving Problems by Searching, ch 10 Classical Planning, ch 11 Planning and Acting in the Real World
> **Other refs** - Berryman & Ziegler, *Prompt Engineering for LLMs* (2024) Ch. 3 Moving to Chat (Moving Beyond Chat to Tools), Ch. 8 Conversational Agency (tool usage, ReAct, building a conversational agent); Huyen, *AI Engineering: Building Applications with Foundation Models* (2025) Ch. 6 RAG and Agents (Agents: agent overview, tools, planning, agent failure modes and evaluation); Biswas & Talukdar (2025) ch 2 Principles of Agentic Systems, ch 3 Essential Components of Intelligent Agents, ch 5 Enabling Tool Use and Planning in Agents; Anthropic, *Building effective agents* <https://www.anthropic.com/engineering/building-effective-agents>; OpenAI, *A practical guide to building agents* <https://cdn.openai.com/business-guides-and-resources/a-practical-guide-to-building-agents.pdf>; Google/Kaggle *Agents* whitepaper <https://www.kaggle.com/whitepaper-agents>; Yao et al., ReAct <https://arxiv.org/abs/2210.03629>; Yang et al., SWE-agent <https://arxiv.org/abs/2405.15793>; Claude Agent SDK <https://platform.claude.com/docs/en/agent-sdk/overview>; tool use docs <https://platform.claude.com/docs/en/agents-and-tools/tool-use/overview>; *Building a Coding Agent* <https://youtube.com/watch?v=s7ZzkdvCMDY>; *Dive into Claude Code* <https://arxiv.org/pdf/2604.14228>
> **Model course** - Stanford CS146S F25 Wk 2 ("Building a coding agent from scratch"); F26 Wk 1 ("build Claude Code in 200 lines"; "system prompts of state-of-the-art coding agents"); Berkeley CS294/194-196 F24 (ReAct; SWE-agent and OpenHands lectures)

AIMA 3rd ed. predates LLMs: use it for the agent vocabulary and planning, not for how LLM agents
are implemented.

---
## Learning goals

1. Draw the agent loop (model → tool call → observation → model …) and name where it stops.
2. Name the core tool set of a coding agent (read, list/search, write, edit, bash) and explain
   why an *edit* tool beats "rewrite the whole file".
3. Read a production agent's system prompt and tool definitions and say what each section does.
4. Distinguish workflows (you own the control flow) from agents (the model owns it), and pick
   the lowest tier that solves the task.
5. Explain the agent–computer interface (ACI) idea from SWE-agent and apply it to tool design.
6. Map an LLM coding agent onto AIMA's agent taxonomy and PEAS description.

## Key concepts

**Agent (AIMA ch 2).** Anything that perceives its environment through sensors and acts through
actuators; the *agent function* maps percept histories to actions. Taxonomy: simple reflex,
model-based reflex, goal-based, utility-based, learning agents. Task environment = PEAS
(Performance measure, Environment, Actuators, Sensors). A coding agent: P = tests pass and the
diff is accepted; E = repository + shell + network; A = edit/write/bash tools; S = tool outputs.
Its environment is partially observable (it only sees what it reads), sequential and stochastic.

**The loop.**
```
messages = [system, user_task]
repeat until stop:
    reply = model(messages, tools)
    if reply has no tool calls: stop (final answer)
    for call in reply.tool_calls: result = execute(call)   # gated by permissions
    messages += [reply, tool_results]
```
Stop conditions: no more tool calls, a step budget (`max_iterations`), a token or cost budget,
a human interrupt. Every autonomous loop needs one (`rules/agents.md` #4).

**ReAct.** Interleave reasoning traces and actions, so observations update the plan. Modern tool
calling implements it natively: the model emits text and structured `tool_use` blocks, the
harness returns `tool_result` blocks.

**Core tools.** `read_file(path, offset, limit)`, `list`/`glob`, `grep`, `edit(path, old, new)`
(exact-match replace: small diffs, cheap to verify, fails loudly if `old` is not unique),
`write` (new files), `bash` (run tests, linters, git). The bash tool is the most powerful and
the most dangerous; production agents gate it with allow/ask/deny lists and sandboxes.

**System prompt.** Production coding-agent prompts cover: identity and tone; tool-use policy
(prefer dedicated tools to bash, read before edit); task procedure (explore, plan, verify);
safety (no destructive git, no secrets); output style. Project memory files (CLAUDE.md,
AGENTS.md) are appended to it (Unit 05).

**Agent–computer interface (SWE-agent).** Models are a new kind of user; interfaces built for
humans (raw `vim`, unbounded `cat`) waste context and cause errors. SWE-agent designed
LM-friendly commands: windowed file viewer, search with capped results, an edit command with a
linter that rejects syntactically broken edits. Lesson: tool design is UX design for a model.

**Workflows vs agents** (*Building effective agents*). Start with the simplest thing: a single
call with retrieval; then *workflows* with code-defined control flow — prompt chaining, routing,
parallelization, orchestrator-workers, evaluator-optimizer; only then an *agent* (model-directed
loop) for open-ended tasks whose steps you cannot predict. Agents trade cost and latency for
flexibility and compound errors over steps.

**Planning (AIMA ch 3, 10–11).** Search over states with a goal test; classical planning
(STRIPS-style actions with preconditions and effects); ch 11 adds execution monitoring and
replanning when the world does not match the plan. An LLM agent plans in natural language and
replans after each observation, which is ch 11's "planning and acting" without a formal model.

**Components** (Biswas ch 3, 5): perception (inputs), knowledge/memory, reasoning/planning,
action (tools), learning. Tool use needs a selection step (which tool) and an argument step
(what input), both done by the model from the tool's name, description and schema.

**Live material in this repo.** `.claude/agents/*.md` are agent definitions: YAML frontmatter
(`name`, `description` the coordinator reads to route, a `tools` whitelist, a `model` tier) plus
a system prompt. Compare `reviewer.md` (`tools: Read, Grep, Glob, Bash`: no
Edit/Write, but Bash remains — what does that leave open?) with `implementer.md` (adds Write
and Edit). `.claude/settings.json` shows the permission layer around the bash tool
(`allow` / `ask` / `deny`), and `.claude/hooks/guard_context.py` is a PreToolUse gate that
blocks a call by exiting 2. Read `rules/agents.md` #1–#6 as the design rules.

## Common pitfalls

- No step limit: a confused agent loops on the same failing command and burns budget.
- A bash tool with no confirmation or deny list in a repo that holds secrets.
- Returning unbounded tool output (a 20,000-line log) into the context.
- Tool errors returned as stack traces with no hint of how to recover.
- Reaching for an agent when a two-step prompt chain with a validation step would do.
- Letting the agent judge its own success ("I have fixed it") instead of a test result.

## Code patterns

Minimal loop with the Anthropic SDK (truncate outputs, cap steps, confirm before bash):

```python
import os, subprocess, anthropic
client, MODEL = anthropic.Anthropic(), os.environ["MODEL"]
TOOLS = [{"name": "bash", "description": "Run a shell command in the repo root. Returns "
          "the last 4000 chars of stdout+stderr and the exit code.",
          "input_schema": {"type": "object", "properties": {"cmd": {"type": "string"}},
                           "required": ["cmd"]}}]

def run_bash(cmd: str) -> str:
    if input(f"run `{cmd}`? [y/N] ") != "y":
        return "DENIED by user. Propose a different approach."
    r = subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=120)
    return f"exit={r.returncode}\n{(r.stdout + r.stderr)[-4000:]}"

def agent(task: str, max_steps: int = 20) -> str:
    msgs = [{"role": "user", "content": task}]
    for _ in range(max_steps):
        r = client.messages.create(model=MODEL, max_tokens=4096, tools=TOOLS, messages=msgs)
        msgs.append({"role": "assistant", "content": r.content})
        if r.stop_reason != "tool_use":
            return "".join(b.text for b in r.content if b.type == "text")
        msgs.append({"role": "user", "content": [
            {"type": "tool_result", "tool_use_id": b.id, "content": run_bash(**b.input)}
            for b in r.content if b.type == "tool_use"]})
    return "STOPPED: step budget exhausted"
```

## Self-check questions

1. Write the PEAS description of a coding agent fixing a failing test.
2. Why is `edit(path, old, new)` with an exact-match `old` safer than `write(path, content)`?
3. Give two stop conditions besides "the model stopped calling tools".
4. Which of the five workflow patterns would you use to translate 200 files, and why not an agent?
5. What did SWE-agent change about file viewing and editing, and what problem did each change solve?
6. In `.claude/agents/`, which agents lack Edit/Write, and is that enough to stop them changing files?
7. How does AIMA ch 11's execution monitoring map onto an agent reading test output?

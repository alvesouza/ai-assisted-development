# Lab 03 - Build a coding agent in about 200 lines

> **Unit rule file** - `rules/03_coding-agent-anatomy.md`
> **Deck** - `Aula/class-03/class-03-coding-agent-anatomy.pdf`
> **Language** - Python
> **Model-course link** - CS146S Fall 2026 Week 1 session "Course intro + build Claude Code in 200 lines" (Fall 2025 Week 2: "Building a coding agent from scratch"); video *Building a Coding Agent* https://youtube.com/watch?v=s7ZzkdvCMDY. Optional warm-up: CS146S Fall 2025 week2 *First Steps in the AI IDE* https://github.com/mihail911/modern-software-dev-assignments/tree/master/week2

## Goal

Write a minimal coding agent yourself, so that the agent loop (model -> tool call ->
observation -> model) stops being a black box. Then compare it with the production setup
this repository ships in `.claude/`.

## Setup

- Hardware: any laptop. OS: any, Python 3.11+.
- Model access: `ANTHROPIC_API_KEY` in `.env` (see `.env.example`); never commit `.env`.
  Use the Messages API tool-use interface directly, not an agent framework.
- Data: a scratch directory `sandbox/` the agent works in. Never point it at this repo.
- Cost: each task is a multi-turn loop; the step limit also caps spend. Log tokens per run.

## Tasks

1. Read this repo's own setup first: `ls .claude .claude/agents .claude/hooks rules`.
   Read `.claude/settings.json` (permissions `allow`/`ask`/`deny`, hooks),
   `.claude/agents/scout.md` and `.claude/agents/implementer.md` (tool lists, model,
   procedure) and `rules/agents.md`. Note which of these ideas your agent will copy.
2. Implement `agent.py`: a loop that sends the conversation plus tool definitions, executes
   any `tool_use` blocks, appends `tool_result` blocks, and stops on a final answer.
3. Four tools with JSON schemas and clear descriptions: `read_file(path)`,
   `list_dir(path)`, `edit_file(path, old, new)` (exact-match replace, error if not unique),
   `bash(command)`.
4. Guardrails: a step limit (for example 25 tool calls), paths confined to `sandbox/`, and
   a confirm-before-bash gate that prints the command and waits for `y`. Compare the gate
   with what `.claude/hooks/guard_context.py` blocks and why it exits with code 2.
5. Log every turn (tool name, arguments, result size, tokens) to `runs/<task>.jsonl`.
6. Run it on 5 small tasks in `sandbox/`, e.g.: fix a failing test; add a CLI flag; rename
   a function across 3 files; write tests for a pure function; explain a stack trace and
   fix the bug.
7. For each task, record: solved (your tests pass) yes/no, tool calls, tokens, bash
   confirmations you refused.

## Measurable target

| Quantity | Value |
|---|---|
| Tasks solved, out of 5 (judged by tests you wrote before the run) | measure it |
| Median tool calls per solved task | measure it |
| Total input / output tokens over the 5 tasks | measure it |
| Bash commands refused at the gate | measure it |

Depends on the model, the step limit and the tool descriptions. Change one tool
description, rerun the 5 tasks, and report the difference.

## Deliverable

`Labs/lab-03-coding-agent-anatomy/`: `agent.py` (aim for about 200 lines), `tools.py` if
split, `sandbox/` task fixtures with their tests, `runs/*.jsonl`, `RESULTS.md` (table
above plus a short comparison with `.claude/settings.json` and `.claude/agents/*.md`),
`transcript/`, `REFLECTION.md` (300 words, without AI).

## Readings

- Russell & Norvig, *AIMA* 3rd ed.: ch 2 (Intelligent Agents), ch 3 (Solving Problems by Searching), ch 10–11 (Classical Planning; Planning and Acting in the Real World).
- Biswas & Talukdar, *Building Agentic AI Systems*: ch 2 (Principles of Agentic Systems), ch 3 (Essential Components of Intelligent Agents), ch 5 (Enabling Tool Use and Planning in Agents).
- Anthropic, *Building effective agents* https://www.anthropic.com/engineering/building-effective-agents
- OpenAI, *A practical guide to building agents* https://cdn.openai.com/business-guides-and-resources/a-practical-guide-to-building-agents.pdf
- Google/Kaggle, *Agents* whitepaper https://www.kaggle.com/whitepaper-agents
- ReAct https://arxiv.org/abs/2210.03629 · SWE-agent https://arxiv.org/abs/2405.15793
- Claude Agent SDK https://platform.claude.com/docs/en/agent-sdk/overview · Tool use https://platform.claude.com/docs/en/agents-and-tools/tool-use/overview

## Standing rules (Brown Agentic Studio)

- Commit the agent transcript of every AI-assisted session in `transcript/`.
- Write `REFLECTION.md` (300 words) without AI help.
- The agent's tests pass your review before its code does.

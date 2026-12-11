# Lab 02 - Prompting and writing specifications

> **Unit rule file** - `rules/02_prompting-specs.md`
> **Deck** - `Aula/class-02/class-02-prompting-specs.pdf`
> **Language** - Python
> **Model-course link** - CS146S Fall 2025 Week 1 assignment *LLM Prompting Playground* https://github.com/mihail911/modern-software-dev-assignments/tree/master/week1

## Goal

Practise the prompting techniques the CS146S playground drills, then move from prompts to
specifications: write a one-page spec for a small CLI tool, have an agent build it from the
spec alone, and log every point where the spec was ambiguous.

## Setup

- Hardware: any laptop. OS: any, Python 3.11+.
- Model access: `ANTHROPIC_API_KEY` in `.env` (see `.env.example`), or the provider the
  CS146S assignment expects; record which. Never commit `.env`.
- Coding agent: Claude Code (or another agent; record which and its version).
- Data: none beyond the assignment repo.
- Cost: low; the playground prompts are short. The agent build in part B is the larger
  spend.

## Tasks

**A. Playground (CS146S week1).**
1. Clone https://github.com/mihail911/modern-software-dev-assignments and complete `week1/`
   as its instructions describe.
2. For each technique you use (zero-shot, few-shot, chain-of-thought, output format,
   role/system prompt), keep the prompt that worked and one that failed, with the failing
   output.

**B. Spec to code.**
3. Write `SPEC.md`, one page, for a small CLI tool (for example `csvstat`: column types,
   counts, min/max/mean per numeric column, `--json` output). Include: purpose, inputs,
   outputs with an example, error cases, non-goals, and acceptance tests in plain words.
4. Freeze the spec (commit it). Start a fresh agent session and give it only `SPEC.md`
   and "implement this, with tests".
5. Every time the agent asks a question, guesses, or builds something the spec did not
   say, log it in `AMBIGUITY_LOG.md`: spec line, what the agent did, what you meant.
6. Write your own 10 acceptance tests from the spec, without looking at the code, and run
   them against the agent's build.
7. Revise the spec to close each logged ambiguity (`SPEC_v2.md`), rebuild from scratch in
   a new session, rerun your 10 tests.

## Measurable target

| Quantity | v1 spec | v2 spec |
|---|---|---|
| Ambiguities logged | measure it | measure it |
| Your acceptance tests passed (out of 10) | measure it | measure it |
| Agent clarification questions | measure it | measure it |

The counts depend on the tool's size, the agent and the model; report them.

## Deliverable

`Labs/lab-02-prompting-specs/`: `playground/` (your week1 work), `SPEC.md`, `SPEC_v2.md`,
`AMBIGUITY_LOG.md`, `tool_v1/`, `tool_v2/`, `acceptance_tests/`, `RESULTS.md`,
`transcript/`, `REFLECTION.md` (300 words, without AI).

## Readings

- Hunt & Thomas, *The Pragmatic Programmer*: ch 7 *Before the Project* (§36 The Requirements Pit, §39 The Specification Trap, §40 Circles and Arrows); ch 2 §13 Estimating.
- Biswas & Talukdar, *Building Agentic AI Systems*: ch 7 (focused system prompts and instructions for agents).
- Anthropic prompt engineering docs https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/overview
- OpenAI prompt engineering guide https://platform.openai.com/docs/guides/prompt-engineering
- Prompting Guide https://www.promptingguide.ai/techniques
- *Specs Are the New Source Code* https://blog.ravi-mehta.com/p/specs-are-the-new-source-code
- OpenSpec https://openspec.dev

## Standing rules (Brown Agentic Studio)

- Commit the agent transcript of every AI-assisted session in `transcript/`.
- Write `REFLECTION.md` (300 words) without AI help.
- The agent's tests pass your review before its code does.

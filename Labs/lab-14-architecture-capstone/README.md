# Lab 14 - Capstone: an agent-built project, an OSS contribution, a handbook chapter

> **Unit rule file** - `rules/14_architecture-capstone.md`
> **Deck** - `Aula/class-14/class-14-architecture-capstone.pdf`
> **Language** - Python or C# (your choice; state it in the project README)
> **Model-course link** - CS146S final project (Fall 2026 grading: Final Project 50%, Open Source Contributions 30%, Weekly Assignments 15%, Participation 5%) https://themodernsoftware.dev ; "handbook chapter" idea from Brown CSCI 2953A https://cs.brown.edu/courses/csci2953a/

## Goal

Put the whole course to work on one project and show your judgment, not only the agent's
output: spec, architecture decisions, tests, evals, CI gates and a security review, plus
one merged open-source contribution and a written account of what worked and what failed.

## Setup

- Everything from Labs 02–13: your spec template, subagents, hooks, eval harness, CI gates,
  Semgrep, the threat-model template.
- Model access as before; keys only in `.env` or repository secrets.
- Time: plan for several weeks; the OSS contribution depends on maintainers' response time,
  so start it first.

## Tasks

**1. Project.**
1. Write `SPEC.md` (Lab 02 format) for a non-trivial project: at least two components and
   one external dependency (an API, a database or a queue).
2. Record at least 3 Architecture Decision Records (`docs/adr/NNNN-title.md`: context,
   decision, consequences, alternatives rejected), each with the trade-off you made that an
   agent could not make for you.
3. Build it with agents, using the workflow from Lab 06 that worked best for you.
4. Tests audited by you (Lab 07), mutation score reported; evals for any LLM feature
   (Labs 11–12); CI gates (Lab 13); a security review with threat model (Lab 10), using
   `.claude/agents/security-reviewer.md` or `/secreview` as a second reader.

**2. Open-source contribution.**
5. Find a real issue in an OSS project you use. Read its CONTRIBUTING guide and its AI
   policy. Disclose agent use if the project asks.
6. Get one PR merged. Keep the transcript and the review thread.

**3. Handbook chapter.**
7. Write `HANDBOOK.md` (2,000–4,000 words) on the workflows and failure modes you saw
   across the course, drawn from your transcripts and reflections, with evidence (links to
   transcripts, numbers from your `RESULTS.md` files).

## Measurable target

| Quantity | Value |
|---|---|
| ADRs written | count them (at least 3) |
| Mutation score of the project's test suite | measure it |
| Eval pass rate of the LLM feature (if any), with 95% bootstrap CI | measure it |
| Security findings: found / fixed / accepted with justification | count them |
| CI gates required on `main` | list them |
| OSS PRs merged | 1 (link it) |

## Deliverable

`Labs/lab-14-architecture-capstone/`: `README.md` (this file) plus `PROJECT.md` with a link
to the project repo, `SPEC.md`, `docs/adr/`, the OSS PR link and thread summary,
`HANDBOOK.md`, `RESULTS.md`, `transcript/`, `REFLECTION.md` (300 words, without AI).
Defend the project in a review: explain any file the reviewer points at without the agent.

## Readings

- Richards & Ford, *Fundamentals of Software Architecture*: ch 2 (Architectural Thinking), ch 18 (Choosing the Appropriate Architecture Style), ch 19 (Architecture Decisions), ch 22 (Making Teams Effective).
- Ford, Richards, Sadalage & Dehghani, *Software Architecture: The Hard Parts*: ch 1 (What Happens When There Are No "Best Practices"?), ch 15 (Build Your Own Trade-Off Analysis).
- Forsgren, Humble & Kim, *Accelerate*: ch 7–11 (management, product, sustainability, culture, leadership).
- Hunt & Thomas, *The Pragmatic Programmer*: ch 8 §41 Pragmatic Teams, §46 Pride and Prejudice.
- Russell & Norvig, *AIMA* 3rd ed.: ch 26–27 (Philosophical Foundations; AI: The Present and Future).
- Biswas & Talukdar, *Building Agentic AI Systems*: ch 11 (Conclusion and Future Outlook).
- CS146S F26 W10 readings: SlopCodeBench https://scbench.ai ; *Does AI Spending Translate to Faster Shipping?* https://substack.com/home/post/p-221357696
- DORA 2025 report https://dora.dev/research/2025/dora-report/
- Brown CSCI 2953A topic list https://cs.brown.edu/courses/csci2953a/ (use as a self-check)

## Standing rules (Brown Agentic Studio)

- Commit the agent transcript of every AI-assisted session in `transcript/`.
- Write `REFLECTION.md` (300 words) without AI help.
- The agent's tests pass your review before its code does.

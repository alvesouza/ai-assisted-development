# Lab 08 - AI code review: recall on planted defects

> **Unit rule file** - `rules/08_ai-code-review.md`
> **Deck** - `Aula/class-08/class-08-ai-code-review.pdf`
> **Language** - C# (ASP.NET Core minimal API, xUnit)
> **Model-course link** - CS146S Fall 2025 Week 7 assignment *Code Review Reps* https://github.com/mihail911/modern-software-dev-assignments/tree/master/week7

## Goal

Do the CS146S review reps, then measure an AI reviewer the way you would measure any
detector: plant known defects, count what it finds, count what it invents, and compare with
your own review.

## Setup

- Hardware: any laptop. OS: any, .NET SDK (current LTS), git, a GitHub repo you own.
- AI reviewer: one of Claude Code (`/code-review` or this repo's `.claude/skills/pr-review`
  and `.claude/agents/reviewer.md`), the Claude Code GitHub Action, or another review bot;
  record which. Keys as repository secrets or in `.env`, never committed.
- Data: a small minimal-API service you write first (`dotnet new web`), for example an
  orders API with 5–8 endpoints, EF Core or in-memory storage, and an xUnit test project
  (`dotnet new xunit`). Keep it small enough to review by hand.
- Cost: one review per PR; 10 PRs or fewer.

## Tasks

1. Complete the CS146S week7 *Code Review Reps* assignment as written.
2. Build the service on `main` with passing tests (`dotnet build`, `dotnet test`).
3. Write 5 custom review rules for the reviewer (for example: no `async void`; every
   endpoint validates input; no string-built SQL; `CancellationToken` passed through; no
   secrets in `appsettings.json`). Put them where your reviewer reads them.
4. Plant 10 known defects across 3–5 PRs: about 4 logic (off-by-one, wrong comparison,
   missing null check), 3 security (SQL injection via `FromSqlRaw`, missing authorization,
   secret in config), 3 design (duplicated logic, a god method, a leaky abstraction). Write
   the list in a sealed `DEFECTS.md` before any review runs.
5. Review each PR yourself first, without AI; record findings.
6. Run the AI reviewer on each PR; record every finding.
7. Classify each finding: true positive (matches a planted defect), real but unplanted
   issue, or false positive.

## Measurable target

| Quantity | You | AI reviewer |
|---|---|---|
| Recall: planted defects found / 10 | measure it | measure it |
| Recall by class (logic / security / design) | measure it | measure it |
| False positives | count them | count them |
| Real unplanted issues found | count them | count them |
| Custom rules that fired correctly / 5 | — | measure it |

Ten defects give a coarse estimate; report counts, not percentages with false precision.

## Deliverable

`Labs/lab-08-ai-code-review/`: `service/` (solution, projects, tests), `DEFECTS.md`,
`RULES.md` (your 5 rules), `findings.csv` (PR, reviewer, finding, class, verdict),
`RESULTS.md`, `transcript/`, `REFLECTION.md` (300 words, without AI).

## Readings

- Gamma et al., *Design Patterns*: ch 1 (Introduction: designing for change), ch 2 (A Case Study).
- Hunt & Thomas, *The Pragmatic Programmer*: ch 2 §7 The Evils of Duplication, §8 Orthogonality; ch 5 §26 Decoupling and the Law of Demeter.
- Richards & Ford, *Fundamentals of Software Architecture*: ch 3 (Modularity), ch 6 (Measuring and Governing Architecture Characteristics).
- *How to review code effectively* (GitHub staff engineer) https://github.blog/developer-skills/github/how-to-review-code-effectively-a-github-staff-engineers-philosophy/
- Cloudflare, *AI code review* https://blog.cloudflare.com/ai-code-review
- Greptile, *How to build a code review agent* https://greptile.com/blog/how-to-build-a-code-review-agent
- Graphite, *AI code review implementation best practices* https://graphite.dev/guides/ai-code-review-implementation-best-practices
- SlopCodeBench https://scbench.ai

## Standing rules (Brown Agentic Studio)

- Commit the agent transcript of every AI-assisted session in `transcript/`.
- Write `REFLECTION.md` (300 words) without AI help.
- The agent's tests pass your review before its code does.

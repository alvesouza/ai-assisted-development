# Lab 13 - Issue-to-PR pipeline and DORA metrics for agent PRs

> **Unit rule file** - `rules/13_delivery-impact.md`
> **Deck** - `Aula/class-13/class-13-delivery-impact.pdf`
> **Language** - Python (GitHub Actions YAML for the pipeline)
> **Model-course link** - CS146S Fall 2025 Week 9 (*Agents Post-Deployment*, no assignment listed) and Fall 2026 Weeks 8–9 (*Background Agents*; *The Software Factory*); example pipeline: Warp factory issue-to-PR https://github.com/warpdotdev/warp-factory-examples/tree/main/examples/02-sdlc-issue-to-pr

## Goal

Build a pipeline where labelling an issue makes an agent open a PR, and that PR must pass
the same gates as yours before a human reviews it. Then measure delivery outcomes, not
lines generated: lead time and change-failure rate for agent PRs vs your own.

## Setup

- A GitHub repository you own with a test suite (Python), GitHub Actions enabled, branch
  protection on `main` requiring the checks below.
- Agent in CI: the Claude Code GitHub Action or a headless `claude -p` step; the API key
  stored as a repository secret (`ANTHROPIC_API_KEY`), never in the workflow file or repo.
  Restrict the agent job's `permissions:` to what it needs.
- Gates: `pytest`, `ruff`, `semgrep scan --error` (from Lab 10), and the Lab 11 eval run as
  a job (a subset if the full set is too slow for CI).
- Duration: 2 weeks of normal work on the repo.
- Cost: one agent run per labelled issue plus CI minutes; cap with `timeout-minutes` and a
  step limit.

## Tasks

1. Write `.github/workflows/agent-pr.yml`: on `issues: labeled` with label `agent`, check
   out, run the agent with the issue body, push a branch, open a PR that links the issue.
2. Write `.github/workflows/gates.yml`: tests, lint, Semgrep, eval subset on every PR.
3. Make the gates required on `main`; the agent cannot merge, you review every PR.
4. Over 2 weeks, label roughly half of your small issues `agent` and do the rest yourself.
   Keep the split honest: decide per issue before you start it.
5. Record per PR: author (agent/you), issue opened, first commit, PR opened, merged,
   review rounds, gates failed, and whether it caused a failure after merge (revert,
   hotfix, or a bug traced to it).
6. Compute lead time (first commit -> merged, median) and change-failure rate (merged PRs
   that needed remediation / merged PRs) per author.

## Measurable target

| Metric (2 weeks) | Agent PRs | Your PRs |
|---|---|---|
| PRs merged | count them | count them |
| Median lead time, first commit -> merge | measure it | measure it |
| Change-failure rate | measure it | measure it |
| PRs that failed a gate at least once | count them | count them |
| Median review rounds | measure it | measure it |

Two weeks give small counts: report raw counts next to every rate and do not generalise.
Results depend on issue size and the gates; note any issue moved between groups.

## Deliverable

`Labs/lab-13-delivery-impact/`: copies of both workflow files, `prs.csv` (one row per PR),
`metrics.py` (computes the table from `prs.csv`), `RESULTS.md`, `transcript/`,
`REFLECTION.md` (300 words, without AI).

## Readings

- Humble & Farley, *Continuous Delivery*: ch 1 (The Problem of Delivering Software), ch 3 (Continuous Integration), ch 5 (Anatomy of the Deployment Pipeline), ch 7 (The Commit Stage), ch 10 (Deploying and Releasing).
- Forsgren, Humble & Kim, *Accelerate*: ch 2 (Measuring Performance), ch 4 (Technical Practices), ch 5 (Architecture).
- Kleppmann, *Designing Data-Intensive Applications*: ch 1 (reliability).
- DORA, *State of AI-assisted Software Development 2025* https://dora.dev/research/2025/dora-report/
- Google SRE book https://sre.google/sre-book/table-of-contents/
- METR developer-productivity RCT https://arxiv.org/abs/2507.09089
- GitHub Copilot docs https://docs.github.com/en/copilot · OpenAI Codex docs https://developers.openai.com/codex
- This repo's `.github/workflows/agent-governance.yml` as an example of CI as the shared enforcement layer.

## Standing rules (Brown Agentic Studio)

- Commit the agent transcript of every AI-assisted session in `transcript/`.
- Write `REFLECTION.md` (300 words) without AI help.
- The agent's tests pass your review before its code does.

# Lab 11 - A 20-task eval harness with error bars

> **Unit rule file** - `rules/11_evals.md`
> **Deck** - `Aula/class-11/class-11-evals.pdf`
> **Language** - Python
> **Model-course link** - none in CS146S (gap (a) in the syllabus). Method: Berkeley CS294/194-196 Agentic AI F25 (SWE-bench Verified; *Adding Error Bars to Evals* https://arxiv.org/pdf/2411.00640); Cornell CS 6158 evaluation-of-LLMs week.

## Goal

Replace "it feels better" with a number and an interval. Build a small SWE-bench-style
harness from your own repos and compare two agent configurations on pass@k, tokens and
wall time, with bootstrap confidence intervals.

## Setup

- Hardware: a machine that runs Docker; tasks run in containers so each starts clean.
- Python 3.11+, Docker. Agent run headless (e.g. `claude -p` with a fixed prompt and
  allowed tools), `ANTHROPIC_API_KEY` in `.env` (never committed, passed to the container
  as an env var, not baked into the image).
- Data: 20 tasks from your own repos (Labs 02–09 are a good source): each a commit, a task
  statement, and hidden tests the agent cannot see.
- Cost: 20 tasks x 3 attempts x 2 configurations = 120 agent runs. Pilot on 3 tasks first.

## Tasks

1. Study this repo's setup as one of the configurations to test: `CLAUDE.md` (tier 0),
   `rules/core.md`, `rules/context.md`, `.claude/settings.json`. Measure the standing
   cost with `python tools/token_report.py`.
2. Write `tasks/NN/` for 20 tasks: `TASK.md`, `repo` (commit hash), `hidden_tests/`, and a
   `check.sh` that copies the hidden tests in after the agent finishes and returns 0 or 1.
3. Write `run.py`: for each task and attempt, start a fresh container from the task's
   commit, run the agent with a timeout and step cap, then run `check.sh`. Log pass,
   tokens, wall time and exit reason to `results.jsonl`.
4. Pick 2 configurations differing in one thing: with vs without `CLAUDE.md`/rules, or
   two models, or two effort levels.
5. Run 3 attempts per task per configuration.
6. Compute pass@1 and pass@3 with the unbiased estimator
   $\text{pass@}k = \mathbb{E}\left[1 - \binom{n-c}{k}/\binom{n}{k}\right]$
   over tasks ($n$ attempts, $c$ passes), and 95% bootstrap CIs by resampling tasks
   (10,000 resamples). Use a paired bootstrap for the difference between configurations.
7. Read 5 failures per configuration in full and label the cause (wrong fix, test
   misunderstood, timeout, environment).

## Measurable target

| Metric | Config A | Config B | B − A (95% CI) |
|---|---|---|---|
| pass@1 | measure it | measure it | measure it |
| pass@3 | measure it | measure it | measure it |
| Median tokens per task | measure it | measure it | measure it |
| Median wall time per task | measure it | measure it | measure it |

With 20 tasks the intervals will be wide; say whether the CI for B − A excludes 0, and do
not claim a difference if it does not.

## Deliverable

`Labs/lab-11-evals/`: `tasks/`, `run.py`, `analyze.py` (pass@k, bootstrap, with an
`assert`-based self-check of the pass@k estimator on a toy case), `results.jsonl`,
`RESULTS.md`, `FAILURES.md`, `transcript/`, `REFLECTION.md` (300 words, without AI). The
harness is reused in Labs 12 and 13.

## Readings

- Goodfellow, Bengio & Courville, *Deep Learning*: ch 11 (Practical Methodology: performance metrics, baselines, debugging strategies).
- Géron, *Hands-On Machine Learning*: ch 2 (End-to-End Machine Learning Project: performance measures, test sets), ch 3 (Classification: precision/recall).
- Russell & Norvig, *AIMA* 3rd ed.: ch 18 (Learning from Examples: evaluating and choosing hypotheses).
- Lakshmanan, Robinson & Munn, *Machine Learning Design Patterns*: ch 5 (Design Patterns for Resilient Serving: Continued Model Evaluation), ch 6 (Reproducibility Design Patterns).
- Anthropic, *Demystifying evals for AI agents* https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents
- Anthropic, *Develop tests* https://platform.claude.com/docs/en/test-and-evaluate/develop-tests
- Husain, *Your AI Product Needs Evals* https://hamel.dev/blog/posts/evals/
- *Judging LLM-as-a-Judge* https://arxiv.org/abs/2306.05685
- SWE-bench leaderboard https://www.swebench.com · *Raising the bar on SWE-bench Verified* https://www.anthropic.com/engineering/swe-bench-sonnet
- *Adding Error Bars to Evals* https://arxiv.org/pdf/2411.00640
- METR developer-productivity RCT https://arxiv.org/abs/2507.09089

## Standing rules (Brown Agentic Studio)

- Commit the agent transcript of every AI-assisted session in `transcript/`.
- Write `REFLECTION.md` (300 words) without AI help.
- The agent's tests pass your review before its code does.

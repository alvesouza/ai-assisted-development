# Unit 11 - Evaluating coding agents and LLM features

> **Class** - 11 (deck: Aula/class-11/class-11-evals.pdf; lab: Labs/lab-11-evals/)
> **Main book** - Goodfellow, Bengio & Courville, *Deep Learning*, ch 11 (Practical Methodology: performance metrics, default baselines, debugging strategies)
> **Other refs** - Berryman & Ziegler, *Prompt Engineering for LLMs* (2024) Ch. 10 Evaluating LLM Applications (offline example suites, LLM-as-judge, SOMA assessment, A/B testing); Jurafsky & Martin, *Speech and Language Processing* (3rd ed. draft of 12 Jan 2025) Ch. 4 §4.7 Evaluation: Precision, Recall, F-measure, §4.8 Test sets and Cross-validation, §4.9 Statistical Significance Testing (paired bootstrap), Ch. 10 §10.4 Evaluating Large Language Models, Ch. 12 §12.6 Evaluating Prompted Language Models; Géron, *Hands-On Machine Learning* (1st ed., 2017), ch 2 (End-to-End Machine Learning Project: performance measures, test sets), ch 3 (Classification: precision/recall); Russell & Norvig, *AIMA* 3rd ed., ch 18 (Learning from Examples: evaluating and choosing hypotheses); Lakshmanan, Robinson & Munn, *Machine Learning Design Patterns*, ch 5 (Design Patterns for Resilient Serving: Continued Model Evaluation), ch 6 (Reproducibility Design Patterns). Huyen, *AI Engineering: Building Applications with Foundation Models* (2025) Ch. 3 Evaluation Methodology (perplexity, functional correctness, similarity to reference data, AI as a judge, comparative evaluation), Ch. 4 Evaluate AI Systems (evaluation criteria, model selection, public benchmarks and contamination, designing an evaluation pipeline) is the best single book here. Web: Anthropic, *Demystifying evals for AI agents* https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents · Anthropic, *Develop tests* https://platform.claude.com/docs/en/test-and-evaluate/develop-tests · Husain, *Your AI Product Needs Evals* https://hamel.dev/blog/posts/evals/ · Zheng et al., *Judging LLM-as-a-Judge* https://arxiv.org/abs/2306.05685 · Chen et al., Codex/HumanEval (pass@k) https://arxiv.org/abs/2107.03374 · SWE-bench https://www.swebench.com · *Raising the bar on SWE-bench Verified* https://www.anthropic.com/engineering/swe-bench-sonnet · Miller, *Adding Error Bars to Evals* https://arxiv.org/pdf/2411.00640 · METR developer-productivity RCT https://arxiv.org/abs/2507.09089
> **Model course** - Not covered by CS146S (gap (a)); Cornell CS 6158 "Evaluation of LLMs" paper week (emergent abilities, SWE-smith, SWE-EVO, ProgramBench) and SpecBench on reward hacking; Berkeley CS294/194-196 Agentic AI F25 (SWE-bench Verified, error bars); Berkeley F24 Ben Mann on measuring agent capabilities

---

## Learning goals

- Build an eval suite for an agent or LLM feature from real tasks, with hidden tests and a
  fixed environment.
- Compute and interpret pass@k, cost per solved task and latency.
- Choose a grader: code-based checks, LLM-as-judge (calibrated), or humans.
- Report results with **error bars** and compare two configurations with a paired test.
- Read benchmark claims critically: contamination, task validity, scaffold effects.
- Separate measured productivity from perceived productivity.

## Key concepts

**Why evals.** Without an eval, every prompt, model or `CLAUDE.md` change is judged by
impressions on a few examples. Husain's loop: look at real traces, write failure-mode
tests (unit-test-like assertions first), add model-graded evals, and iterate. Goodfellow
ch 11 says the same for ML: decide the metric and target first, establish a baseline,
then instrument and debug.

**Anatomy of an agent eval** (Anthropic, *Demystifying evals*): a **task** (prompt plus
starting state), **trials** (repeated runs, since agents are stochastic), a **grader**
(checks the outcome, and optionally the transcript), the **harness** (environment, tools,
sandbox) and the **transcript** (every step, for diagnosis). Grade outcomes, not the exact
path; reset state between trials.

**pass@k.** With $n$ samples per task of which $c$ pass, the unbiased estimator
(Chen et al. 2021) is
$$\text{pass@}k = \mathbb{E}_{\text{tasks}}\left[1 - \frac{\binom{n-c}{k}}{\binom{n}{k}}\right],$$
the probability that at least one of $k$ samples passes. Computing $1-(1-\hat p)^k$ from
$\hat p = c/n$ is biased. pass@1 measures reliability; pass@k measures capability with
retries; for agents also report **pass^k** (all $k$ trials pass) when consistency matters.

**Error bars** (Miller 2024). Treat the task set as a sample. For mean score $\bar s$ over
$n$ tasks, $SE = \sqrt{\hat\sigma^2/n}$ and a 95% interval is $\bar s \pm 1.96\,SE$.
Cluster standard errors when tasks share a source (several tasks from one repo). Compare
configurations **paired** on the same tasks: analyse $d_i = s_{A,i} - s_{B,i}$, whose
variance is smaller than the unpaired one when scores correlate. With few tasks, use the
**bootstrap**: resample tasks with replacement, recompute the statistic, take the 2.5th and
97.5th percentiles. Plan sample size before running: small suites cannot detect small gains.

**Graders.**
- *Code-based*: hidden unit tests, type checks, lint, exact or regex match. Cheap,
  deterministic, objective; preferred whenever the outcome can be checked by a program.
- *LLM-as-judge* (Zheng et al.): scales to open-ended output but has **position bias**
  (prefers an answer by its slot), **verbosity bias** (prefers longer answers) and
  **self-enhancement bias** (prefers its own model's output). Mitigate: swap positions and
  average, use rubrics with explicit criteria, grade one dimension at a time, and measure
  agreement with human labels before trusting it.
- *Human*: the reference for judgment tasks; expensive; use it to calibrate the others.

**Benchmarks.** SWE-bench draws tasks from real GitHub issues; **SWE-bench Verified** is a
human-validated subset of 500 tasks that removes under-specified issues and unfair tests.
Scores depend on the scaffold (tools, prompts, retries), not only the model. Risks:
**contamination** (tasks or fixes in training data, so prefer tasks created after the
model's cutoff or from your own private repos), overfitting to the benchmark, and **reward
hacking** (an agent that edits tests or special-cases inputs; Cornell's SpecBench week).

**Productivity is a separate measurement.** The METR study (Becker et al. 2025) was a
randomized controlled trial: experienced open-source developers worked on real issues in
their own repositories, each issue randomly assigned to allow or disallow AI tools. It
found that developers took longer with AI allowed, although they expected and afterwards
believed they had been sped up. Lesson for this course: measure time and outcomes, do not
survey impressions; results depend on task type, repo familiarity and tool maturity.

**Offline vs online.** Offline evals gate changes in CI (Unit 13); online monitoring
(MLDP ch 5, Continued Model Evaluation) catches drift after release. Reproducibility
(MLDP ch 6): pin model version, prompt, tools, seeds where available and environment image.

**This repo as eval material.** `tools/token_report.py` measures the standing token cost of
`CLAUDE.md`, rule packs and skills; pairing it with a task suite gives the
cost-versus-success trade-off of a context configuration (e.g. `python tools/profile.py`
profiles, with and without a rule pack).

## Common pitfalls

- Twenty hand-picked examples and no held-out set; you tune to them.
- Reporting one run per task for a stochastic agent, with no interval.
- Comparing configurations on different task sets, or unpaired.
- An LLM judge from the same model family as the system under test, never checked against humans.
- Tests visible to the agent, so it can satisfy them rather than the task.
- Ignoring cost and latency; a config that solves one more task at triple the tokens may lose.
- Citing a public benchmark score as evidence for your codebase.

## Code patterns

Unbiased pass@k (Python):

```python
from math import comb

def pass_at_k(n: int, c: int, k: int) -> float:
    if n - c < k:
        return 1.0
    return 1.0 - comb(n - c, k) / comb(n, k)

assert pass_at_k(10, 0, 3) == 0.0 and pass_at_k(10, 10, 1) == 1.0
```

Paired bootstrap CI for the difference between two configurations:

```python
import numpy as np

def paired_bootstrap(a, b, reps=10_000, seed=0):
    rng = np.random.default_rng(seed)
    d = np.asarray(a, float) - np.asarray(b, float)      # per-task score differences
    idx = rng.integers(0, len(d), size=(reps, len(d)))
    means = d[idx].mean(axis=1)
    return d.mean(), np.percentile(means, [2.5, 97.5])
```

Position-swapped LLM judge:

```python
def judge_pair(q, x, y):
    first = judge(q, a=x, b=y)          # returns "a", "b" or "tie"
    second = judge(q, a=y, b=x)
    flip = {"a": "b", "b": "a", "tie": "tie"}[second]
    return first if first == flip else "tie"   # disagreement counts as no preference
```

## Self-check questions

1. Why is $1-(1-c/n)^k$ a biased estimator of pass@k?
2. When do you report pass@1, pass@k and pass^k, and what decision does each support?
3. You have 20 tasks and configuration A beats B by one task. What would you compute before
   claiming A is better?
4. Name the three LLM-as-judge biases from Zheng et al. and one mitigation for each.
5. What makes SWE-bench Verified different from SWE-bench, and what can still contaminate it?
6. How would you detect reward hacking in an agent's solutions?
7. Why did the METR study use randomization per issue rather than a developer survey?

---
quiz: "Class 11 — Evaluating Coding Agents and LLM Features: foundations"
tags:
  foundations: "Foundations: the problem, what solved means, and how we know"
  formal-setup: "Formal definition of the problem"
  conditions: "Correctness and acceptance conditions"
  assumptions: "Working assumptions and what each one buys"
  formal-results: "How results are stated formally"
  empirics: "How results are measured and tested"
---

## foundations

Q: In the course's anatomy of an agent eval, what does the grader score, and why does that choice define what a passed task means?
- The transcript's final message, since an agent that reports success has by definition completed the task it was given
- The exact sequence of tool calls, since a correct agent must follow the same path as the reference solution each time
- The outcome, the final state of the environment, since the agent's claim that tests pass is not evidence that they do
- The number of steps taken, since an agent that finishes in fewer steps has necessarily understood the task better
<!-- YW5zOjI= -->
> A task has inputs and success criteria; a trial is one attempt; the grader scores the outcome, whether the file, row or PR actually changed. Grading the agent's claim is a listed pitfall, and grading the exact path penalizes valid alternative solutions. Transcripts are for diagnosis.
> Ref: rules/11_evals.md, Key concepts (Anatomy of an agent eval); Aula/class-11 deck, "Vocabulary (Anthropic, \emph{Demystifying evals for AI agents})" and "Trials, outcomes and graders"

Q: Why does the course say that you always evaluate a model and its harness together, never the model alone?
- Because harnesses are standardized across vendors, so any difference in score can be traced back to the model only
- Because the scaffold's tools, prompts and retries change the score, so a result belongs to the model plus harness
- Because models cannot run without a harness, so scores are reported per harness only for reasons of convenience
- Because the harness grades the outcome, so a stricter harness simply lowers every model's score by the same amount
<!-- YW5zOjE= -->
> The agent harness is the scaffold that turns a model into an agent; SWE-bench Verified results are reported for a specific harness. Changing tools, prompts or retries changes the score, so citing a model's public score as evidence for your own setup ignores the scaffold.
> Ref: rules/11_evals.md, Key concepts (Benchmarks); Aula/class-11 deck, "Vocabulary (Anthropic, \emph{Demystifying evals for AI agents})" and "Reading coding benchmarks critically"; Huyen, *AI Engineering* (2025), Ch. 4 Evaluate AI Systems (model selection, public benchmarks)

## formal-setup

Q: With $n$ samples per task of which $c$ pass, which expression is the unbiased per-task pass@k estimator of Chen et al.?
- $1-(1-c/n)^k$, the chance that at least one of $k$ independent draws passes when the pass rate equals $c/n$
- $\binom{c}{k}/\binom{n}{k}$, the chance that a random subset of $k$ samples drawn from the $n$ holds only correct ones
- $c/n$ raised to the power $k$, the chance that $k$ independent draws all pass when the pass rate equals $c/n$
- $1-\binom{n-c}{k}/\binom{n}{k}$, one minus the chance that a random subset of $k$ samples holds no correct one
<!-- YW5zOjM= -->
> $\binom{n-c}{k}/\binom{n}{k}$ is the probability a random $k$-subset has no correct sample, so one minus it is pass@k. Plugging $\hat p=c/n$ into $1-(1-\hat p)^k$ is biased. $\binom{c}{k}/\binom{n}{k}$ is pass^k, all $k$ correct, a consistency metric.
> Ref: rules/11_evals.md, Key concepts (pass@k); Aula/class-11 deck, "Estimators: what you can compute from $n$ trials" and "Proposition 1: the pass@$k$ estimator is unbiased"; Huyen, *AI Engineering* (2025), Ch. 3 Evaluation Methodology (functional correctness)

Q: An LLM judge grades pull-request descriptions. Which protocol matches the course's definition of a usable judge?
- A single 1 to 10 quality score per description, given by the same model family that wrote it, to keep style consistent
- Binary PASS or FAIL per rubric criterion, with quoted evidence before the verdict, calibrated on human labels
- A free-form verdict after reading the description alone, so the judge is not biased by the diff or the issue text
- A pairwise preference between two descriptions shown in a fixed order, so every comparison uses the same layout
<!-- YW5zOjE= -->
> The judge protocol is binary criteria, a rubric or reference, reasons before the verdict, positions swapped where pairwise, and agreement with 50 to 100 human labels (for example Cohen's kappa) measured before trust. A 1 to 10 scale, a same-family judge, or a fixed order invites verbosity, self-enhancement or position bias.
> Ref: rules/11_evals.md, Key concepts (Graders); Aula/class-11 deck, "LLM-as-a-judge", "A judge prompt with binary criteria" and "Measuring judge--human agreement: Cohen's $\kappa$"; Huyen, *AI Engineering* (2025), Ch. 3 Evaluation Methodology (AI as a judge); Berryman & Ziegler, *Prompt Engineering for LLMs* (2024), Ch. 10 Evaluating LLM Applications ("LLM assessment", "SOMA Assessment")

## conditions

Q: Which condition must the grading tests satisfy for an agent eval trial to count as a valid measurement?
- They must be shown to the agent at the start, so it knows exactly what success means and can work toward it
- They must be written by the agent under test, so that they reflect its own understanding of the issue text
- They must be identical to the repository's existing tests, so the result can be compared with the baseline
- They must stay hidden until the agent stops, and each trial must start from a clean, isolated environment
<!-- YW5zOjM= -->
> Hidden tests are copied in only after the agent stops; otherwise it can special-case or edit them, which is reward hacking. Isolation per trial prevents state from one run leaking into the next, including tests left in an earlier trial's container.
> Ref: rules/11_evals.md, Common pitfalls; Aula/class-11 deck, "Anatomy of an eval harness for coding agents", "One trial, step by step" and "Pitfalls 2: grading and environment"

Q: Configuration A scores 0.62 and B scores 0.58 on the same 50 tasks. What must hold before the course accepts that A is better?
- A paired 95% interval for the per-task difference, such as a paired bootstrap, must exclude zero
- The 4-point gap must exceed the 2-point threshold the team set in advance, which it does in this case already
- Both configurations must be run once more, and A must score higher than B in that second run as well
- The judge model must rate A's transcripts higher on average, which confirms the gap in pass rates
<!-- YW5zOjA= -->
> With $n=50$ and $\hat p\approx0.6$, SE is about 0.069, so a single-config CI is about ±0.14 and a 4-point gap is within noise. Pairing on the same tasks cancels shared difficulty and tightens the interval; the claim holds only if the interval for the mean difference excludes zero.
> Ref: rules/11_evals.md, Key concepts (Error bars); Aula/class-11 deck, "Proposition 3: the standard error of a pass rate", "Proposition 5: pairing removes shared difficulty" and "Worked example 3: answer and interpretation"; Jurafsky & Martin, *Speech and Language Processing* (3rd ed. draft, 12 Jan 2025), Ch. 4 §4.9 Statistical Significance Testing

## assumptions

Q: The standard error $\sqrt{\hat p(1-\hat p)/n}$ for a pass rate over $n$ tasks rests on an assumption. Which one, and what breaks if it fails?
- That $\hat p$ is near one half; if it is not, the formula overstates the error and intervals become too wide
- That the $n$ tasks are independent; if many come from one repo, the true error is wider and clustering is needed
- That each task is run exactly once; if trials are repeated, the formula must use $n$ times the trial count instead
- That the grader is a code test; if an LLM judge is used, the formula no longer applies and no interval exists
<!-- YW5zOjE= -->
> The CLT-based SE treats tasks as independent draws. Tasks sharing a source are correlated, so clustered standard errors, which are wider, are required. Repeated trials reduce within-task variance and are averaged per task before the SE across tasks, not added to $n$.
> Ref: rules/11_evals.md, Key concepts (Error bars); Aula/class-11 deck, "Proposition 3: the standard error of a pass rate", "Derivation of Proposition 3" and "Proposition 6: clustered tasks are fewer than they look"; Miller, Adding Error Bars to Evals

Q: A team tunes its prompt on 20 hand-picked tasks and reports the score on the same 20. Which assumption of a valid eval does that violate?
- That tasks are drawn from real failures, since hand-picked tasks are always too easy for the agent being tested
- That the grader is deterministic, since tuning a prompt makes the code-based graders behave stochastically
- That a held-out set is never tuned against, so the reported score estimates performance on unseen tasks
- That cost is recorded next to pass rate, since tuning raises token use and so lowers the reported score
<!-- YW5zOjI= -->
> A held-out test split, never used for tuning, is what makes the score an estimate of generalization (Géron ch 2; Goodfellow ch 11). Tuning and reporting on the same tasks overfits to them, and twenty tasks with one trial each also gives a very wide interval.
> Ref: rules/11_evals.md, Common pitfalls; Aula/class-11 deck, "Designing the task set", "Development set, held-out set, production" and "Exercise 1: tuning on the test set (Géron ch 1, Ex.\ 18; Lista L11, Q1)"; Jurafsky & Martin, *Speech and Language Processing* (3rd ed. draft, 12 Jan 2025), Ch. 4 §4.8 Test sets and Cross-validation

## formal-results

Q: For one task with $n$ trials and $c$ correct, which statement about pass@k and pass^k as $k$ grows is correct?
- Both rise with $k$, since more trials give the agent more chances, and they coincide only when $c$ equals $n$
- pass@k falls and pass^k rises as $k$ grows, since consistency improves as the agent is given more attempts
- Both equal $c/n$ for every $k$, since the per-trial success rate fully determines both metrics at any $k$
- pass@k rises and pass^k falls as $k$ grows, and the two coincide at $k=1$, where each equals $c/n$
<!-- YW5zOjM= -->
> pass@k asks whether at least one of $k$ passes, so it rises with $k$; pass^k asks whether all $k$ pass, so it falls. At $k=1$ both are $c/n$. Per-trial success 0.75 gives roughly $0.75^3\approx0.42$ for pass^3.
> Ref: rules/11_evals.md, Key concepts (pass@k); Aula/class-11 deck, "pass@$k$ rises, pass$^k$ falls" and "pass@$k$ and pass$^k$: the estimands"

Q: Which statement about paired versus unpaired comparison of configurations A and B on the same tasks is correct?
- If per-task scores of A and B are positively correlated, the variance of the difference $d_i$ is below the unpaired one
- Unpaired comparison is tighter, since it uses two independent samples and so has twice the data of a paired one
- Paired and unpaired comparisons give the same interval whenever both configurations ran on the same task set
- Pairing is valid only if A and B have equal pass rates, since the difference $d_i$ is otherwise biased by design
<!-- YW5zOjA= -->
> $\text{Var}(d_i)=\text{Var}(s_A)+\text{Var}(s_B)-2\,\text{Cov}(s_A,s_B)$; shared task difficulty makes the covariance positive, so the paired variance is smaller and the interval tighter. Comparing unpaired when both ran on the same tasks wastes that information.
> Ref: rules/11_evals.md, Key concepts (Error bars); Aula/class-11 deck, "Proposition 5: pairing removes shared difficulty" and "Pairing, seen as a picture"; Jurafsky & Martin, *Speech and Language Processing* (3rd ed. draft, 12 Jan 2025), Ch. 4 §4.9.1 The Paired Bootstrap Test

## empirics

Q: In METR's 2025 randomized trial, developers believed AI sped them up by about 20% while measured completion time rose by 19%. What is the robust lesson?
- AI tools slow experienced developers down in every setting, so teams should disallow them on mature repositories
- The trial was not randomized, so its result reflects selection of hard tasks and says nothing about AI tools at all
- Self-reports are not measurements, so measure time and outcomes; the setting was narrow, so do not over-generalize
- Developers' estimates were accurate, but the timing data were noisy, so the trial cannot tell which one to trust
<!-- YW5zOjI= -->
> The design was strong: tasks were randomly assigned to allow or disallow AI, on real issues in repos the developers knew. The setting was narrow: experts, familiar large repos, early-2025 tools. The robust finding is the perception gap between believed and measured speed.
> Ref: rules/11_evals.md, Key concepts (Productivity is a separate measurement); Aula/class-11 deck, "Measuring productivity: the METR randomized trial" and "Why randomize per task? The design, drawn"

Q: A vendor cites its SWE-bench Verified score as evidence its agent will work on your C# monorepo. Which threats does the course name?
- Contamination of public fixes, scaffold dependence, reward hacking, and poor transfer from Python repos to yours
- None serious, since Verified removed under-specified issues and unfair tests, so its scores transfer to any codebase
- Only small sample size, since Verified has 500 tasks and so its confidence interval is too wide to rank agents
- Only judge bias, since Verified is graded by an LLM judge whose preferences differ from those of your own team
<!-- YW5zOjA= -->
> Verified's tasks are public issues with public fixes, possibly in training data; the score belongs to model plus harness; agents can special-case or edit tests; and a public Python benchmark says little about your C# code. Grading uses FAIL_TO_PASS and PASS_TO_PASS tests, not a judge. Build your own suite.
> Ref: rules/11_evals.md, Key concepts (Benchmarks) and Common pitfalls; Aula/class-11 deck, "Reading coding benchmarks critically", "Anatomy of a SWE-bench task" and "Contamination and reward hacking: detection in practice"; Huyen, *AI Engineering* (2025), Ch. 4 Evaluate AI Systems (public benchmarks and data contamination)

---
quiz: "Class 11 — Evaluating Coding Agents and LLM Features: concepts"
tags:
  eval-design: "Anatomy of an agent eval"
  eval-stats: "pass@k, pass^k and error bars"
  graders: "Graders and LLM-as-judge"
  benchmarks: "Benchmarks and productivity studies"
---

## eval-design

Q: In agent eval vocabulary, what does it mean to grade the outcome rather than the transcript's claims?
- Score the agent on how closely its sequence of tool calls matches a reference solution path step by step
- Score the agent's final message, since its summary states whether the tests it ran actually passed
- Check the final state of the environment, such as whether the tests really pass when the grader runs them
- Check the agent's reasoning for each step, since a correct plan almost always leads to a correct result
<!-- YW5zOjI= -->
> The outcome is the final state of the environment: did the file, row or PR actually change, not did the agent say it did. Grading the agent's claim ("tests pass") instead of running them is a named pitfall. Matching a reference path is also wrong: the guidance is to grade outcomes, not the exact path, since many valid paths exist.
> Ref: rules/11_evals.md, Key concepts (Anatomy of an agent eval); Anthropic, Demystifying evals for AI agents

Q: Why should the grading tests in a coding-agent eval be copied into the environment only after the agent stops?
- If the agent can see the grading tests, it can special-case them and satisfy the tests rather than the task
- Copying tests in early slows each trial, because the agent spends tokens reading files it does not need
- Visible tests change the agent's prompt length, so results would no longer be comparable across models
- The test runner cannot start until the agent's container is idle, so earlier copying causes timeouts
<!-- YW5zOjA= -->
> Tests visible to the agent let it satisfy them rather than the task, which is reward hacking: special-casing inputs or editing tests. Hidden tests also have to stay hidden from the repo, the issue text and earlier trials' containers. Token cost is a real concern in evals, but it is not the reason tests are hidden.
> Ref: rules/11_evals.md, Key concepts (Benchmarks) and Common pitfalls; deck class-11, "Anatomy of an eval harness for coding agents"
> Similar: rules/11_evals.md, Self-check question 6

## eval-stats

Q: A background agent opens pull requests on its own, with no human picking among candidates, so users see every run. Which metric fits this product?
- pass@k, because it rises with k and so shows the agent's capability when it is allowed several retries
- pass@1 averaged with pass@k, because users care equally about first tries and eventual success
- pass@k with a large k, because a team can always rerun the agent until one of its attempts succeeds
- pass^k, because it requires all k trials to pass and so measures the consistency users experience
<!-- YW5zOjM= -->
> pass@k is the probability that at least one of k samples passes, which fits a developer who reads k candidates and keeps the good one. pass^k requires all k trials to pass, so it measures consistency, which is what matters when users see every run. pass^k falls as k grows while pass@k rises; at k equal to one they coincide.
> Ref: rules/11_evals.md, Key concepts (pass@k); deck class-11, "pass^k: all k tries succeed"
> Similar: rules/11_evals.md, Self-check question 2

Q: Why does the course use the Chen et al. combinatorial estimator for pass@k instead of computing $1-(1-\hat p)^k$ from each task's observed pass rate $\hat p$?
- Because the combinatorial form is cheaper to compute for large k, though both give the same expected value
- Because plugging the estimated pass rate into that expression gives a biased, noisy estimate of pass@k
- Because that expression measures pass^k, the chance that all k samples pass, rather than at least one
- Because that expression only works when k is larger than the number of samples n drawn for each task
<!-- YW5zOjE= -->
> The Chen et al. estimator counts, from n samples with c correct, the probability that a random subset of k contains no correct sample, which is unbiased. Plugging an estimated rate into a nonlinear expression gives a biased estimate. The expression is not pass^k: it still describes "at least one success", just estimated badly.
> Ref: rules/11_evals.md, Key concepts (pass@k); Chen et al., Codex/HumanEval (pass@k)
> Similar: rules/11_evals.md, Self-check question 1

Q: Configurations A and B are run on the same 50 tasks, and A scores a few points higher. What should be computed before claiming A is better?
- The unpaired difference of the two means, since keeping the configurations independent avoids any bias
- A rerun of only the tasks where A won, since the tasks where both agree carry no information about A
- A paired interval on the per-task differences, e.g. a paired bootstrap that resamples tasks, not trials
- A larger number of trials for A alone, since its higher score needs confirming before B is retested
<!-- YW5zOjI= -->
> When both configurations run on the same tasks, analyse the per-task difference: shared task difficulty cancels, so the interval is much tighter than an unpaired comparison. With few tasks, the bootstrap resamples tasks with replacement, because the task is the unit of generalisation. A gap of a few points on 50 tasks can easily be noise.
> Ref: rules/11_evals.md, Key concepts (Error bars) and Code patterns; Miller, Adding Error Bars to Evals; Jurafsky & Martin, *Speech and Language Processing* (3rd ed. draft, 2020), Ch. 4 §4.9 Statistical Significance Testing
> Similar: rules/11_evals.md, Self-check question 3

Q: An eval suite draws many of its tasks from the same repository. What does this imply for the error bars on the pass rate?
- Tasks are not independent, so clustered standard errors are needed, and they are wider than naive ones
- Tasks share difficulty, so the standard error shrinks, because similar tasks cancel each other's noise
- Nothing changes, because the central limit theorem holds regardless of where the tasks were sourced
- The suite must be discarded, because tasks from one repository can never produce a valid estimate
<!-- YW5zOjA= -->
> Tasks that share a source are correlated, so the naive standard error overstates the information in the suite; clustered standard errors correct this and are wider. Cancellation of shared difficulty happens in a paired comparison of two configurations, not when estimating a single pass rate.
> Ref: rules/11_evals.md, Key concepts (Error bars); Miller, Adding Error Bars to Evals

## graders

Q: Which set lists the three LLM-as-judge biases identified by Zheng et al.?
- Recency bias, length-normalization bias and anchoring bias toward the first rubric criterion it reads
- Confirmation bias, sycophancy toward the user and overconfidence in its own numerical ratings
- Position bias, temperature bias and tokenization bias from how each answer is split into tokens
- Position bias, verbosity bias toward longer answers, and self-enhancement bias toward its own outputs
<!-- YW5zOjM= -->
> Zheng et al. found position bias (preferring an answer by its slot), verbosity bias (preferring longer answers) and self-enhancement bias (preferring its own model's output). Mitigations: swap positions and average, use rubrics with explicit criteria, grade one dimension at a time, and measure agreement with humans.
> Ref: rules/11_evals.md, Key concepts (Graders); Zheng et al., Judging LLM-as-a-Judge
> Similar: rules/11_evals.md, Self-check question 4

Q: A team uses a model to judge which of two configurations writes better PR descriptions, and one configuration uses the judge's own model family. What should the team do?
- Trust the judge, because strong judges agree with humans about as well as humans agree with each other
- Swap answer positions, use binary rubric criteria, and check agreement with human labels before trusting it
- Switch to a 1 to 10 holistic scale, since finer scores average out the judge's bias across many items
- Ask the judge to give its verdict first and its reason afterwards, so its reasoning cannot sway the score
<!-- YW5zOjE= -->
> A same-family judge invites self-enhancement bias, and an uncalibrated judge is a named pitfall. The controls are position swapping, binary evidence-first criteria and measured agreement with human labels. Good average agreement with humans does not remove systematic biases, and the deck recommends binary criteria over 1 to 10 scales and the reason before the verdict.
> Ref: rules/11_evals.md, Key concepts (Graders) and Common pitfalls; deck class-11, "LLM-as-a-judge"; Berryman & Ziegler, *Prompt Engineering for LLMs* (2024), Ch. 10 Evaluating LLM Applications ("LLM assessment")

## benchmarks

Q: What is SWE-bench Verified, and what does a score on it measure?
- A larger SWE-bench release with private tasks, so a score measures the model free of any contamination
- A subset rebuilt from C# repositories, so a score transfers directly to enterprise .NET codebases
- A human-validated subset of 500 tasks, and a score measures the model together with its agent scaffold
- A version that grades patches by human review, so a score reflects code quality rather than test results
<!-- YW5zOjI= -->
> SWE-bench Verified is a 500-task subset whose issues and tests were checked by humans to remove under-specified issues and unfair tests. Scores depend on the scaffold (tools, prompts, retries), so a score belongs to model plus harness. Its tasks are public issues with public fixes, so contamination remains a risk.
> Ref: rules/11_evals.md, Key concepts (Benchmarks); SWE-bench; Raising the bar on SWE-bench Verified
> Similar: rules/11_evals.md, Self-check question 5

Q: In the METR randomized trial, experienced developers expected AI tools to speed them up on their own repositories. What was found, and what is the robust lesson?
- Allowing AI increased completion time though developers felt faster; self-reports are not measurements
- Allowing AI cut completion time as developers predicted; surveys of developers are a reliable productivity measure
- Allowing AI had no measurable effect either way; randomized trials are too noisy to say anything about tools
- Allowing AI sped up unfamiliar repos but not familiar ones; tools help most where developers know the code least
<!-- YW5zOjA= -->
> Developers took longer with AI allowed, although they expected and afterwards believed they had been sped up. The setting is narrow (experts, familiar repos, early-2025 tools), so the result should not be over-generalised, but the perception gap is robust: measure time and outcomes rather than surveying impressions.
> Ref: rules/11_evals.md, Key concepts (Productivity is a separate measurement); METR developer-productivity RCT
> Similar: rules/11_evals.md, Self-check question 7

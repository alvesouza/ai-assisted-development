---
quiz: "Class 11 — Evaluating Coding Agents and LLM Features: concepts"
tags:
  foundations: "Foundations: estimator hypotheses, plug-in bias, trials versus tasks"
  metrics: "Choosing metrics and resampling correctly"
  graders: "Graders and LLM-as-judge"
  validity: "Protocol checks, contamination and reward hacking"
---

## foundations

Q: For one task, let $Y_1,\dots,Y_n$ be trial outcomes with per-trial success probability $p$, $C=\sum_t Y_t$, and $k\le n$; when the trials are i.i.d. Bernoulli$(p)$, $\mathbb{E}\bigl[1-\binom{n-C}{k}/\binom{n}{k}\bigr]=1-(1-p)^k$. A harness reuses one container across the $n$ trials, so each trial starts with the files the trial before it left, including any fix it wrote. Which hypothesis fails, and what follows?
- Independence: a later trial can inherit an earlier fix or the tests, so unbiasedness is lost and the answer can leak
- Identical distribution only: the configuration drifted between trials, so the estimator must use $n-1$ in place of $n$
- The bound $k\le n$: shared state merges the trials into one, so pass@$k$ for $k>1$ can no longer be estimated at all
- None of them: unbiasedness needs only outcome grading of each trial, which a reused container still fully allows
<!-- YW5zOjA= -->
> Proposition 1 needs trials that are identically distributed (same configuration, task and starting state) and independent (no shared state: a fresh container each time), plus $k\le n$. A trial that inherits the previous trial's files is neither from the same starting state nor independent, and it can leak the answer. "Fresh environment" is not a detail; the eval harness destroys the container after every trial.
> Ref: rules/11_evals.md, Key concepts (Anatomy of an agent eval); Aula/class-11 deck, "Proposition 1: the pass@$k$ estimator is unbiased", "Trials, outcomes and graders" and "One trial, step by step"

Q: Let $\hat p=C/n$ be the observed pass rate of one task over $n$ trials with true per-trial success $p\in(0,1)$, and $2\le k\le n$. The true values are pass@$k=1-(1-p)^k$ and pass$^k=p^k$. How do the plug-in estimators $1-(1-\hat p)^k$ and $\hat p^{\,k}$ behave in expectation, and why?
- Both are unbiased, because $\hat p$ is unbiased for $p$ and an expectation passes through any function of $\hat p$
- Both are biased low, because any nonlinear function of a noisy estimate is pulled towards zero in expectation
- The first is biased low and the second high: $1-(1-q)^k$ is strictly concave, $q^k$ strictly convex (Jensen)
- The first is biased high and the second low: $1-(1-q)^k$ is strictly convex, $q^k$ strictly concave (Jensen)
<!-- YW5zOjI= -->
> Proposition 2: $\hat p$ is unbiased and not constant, so Jensen's inequality gives $\mathbb{E}f(\hat p)<f(p)$ for the strictly concave $f(q)=1-(1-q)^k$ and $\mathbb{E}g(\hat p)>g(p)$ for the strictly convex $g(q)=q^k$. The plug-in understates capability and overstates consistency (Worked example 1: suite pass@3 $0.552$ against $0.569$, pass$^3$ $0.252$ against $0.236$). The combinatorial estimators of Chen et al. are unbiased for both.
> Ref: rules/11_evals.md, Key concepts (pass@k); Aula/class-11 deck, "Proposition 2: the plug-in estimators are biased" and "Worked example 1: steps (c), (d) and interpretation"; Huyen, *AI Engineering* (2025), Ch. 3 Evaluation Methodology (functional correctness)
> Similar: rules/11_evals.md, Self-check question 1

Q: A suite draws $n$ tasks independently from the distribution $\mathcal D$ of work you care about and runs $K$ trials on each; $p_i$ is task $i$'s per-trial success probability and $s_i$ the mean of its $K$ binary trial scores. Which expression gives $\operatorname{Var}\bar s$, and what does it imply for spending an eval budget?
- $\frac{1}{nK}\bigl(\operatorname{Var}_i(p_i)+\mathbb{E}_i[p_i(1-p_i)]\bigr)$: only the product $nK$ matters, so tasks and trials trade one for one
- $\frac1n\bigl(\operatorname{Var}_i(p_i)+\mathbb{E}_i[p_i(1-p_i)]/K\bigr)$: trials shrink only the within-task term; the floor needs more tasks
- $\frac1n\bigl(\operatorname{Var}_i(p_i)/K+\mathbb{E}_i[p_i(1-p_i)]\bigr)$: trials shrink the between-task term, so they beat adding new tasks
- $\frac1K\bigl(\operatorname{Var}_i(p_i)+\mathbb{E}_i[p_i(1-p_i)]/n\bigr)$: the trial count sets the floor, so add trials before adding tasks
<!-- YW5zOjE= -->
> Proposition 4 (law of total variance): $\mathbb{E}[s_i\mid p_i]=p_i$ and $\operatorname{Var}(s_i\mid p_i)=p_i(1-p_i)/K$, so $\operatorname{Var}s_i=\operatorname{Var}(p_i)+\mathbb{E}[p_i(1-p_i)]/K$; independent tasks divide by $n$. Extra trials cut only the within-task term; the between-task floor $\sqrt{\operatorname{Var}(p_i)/n}$ falls only with more tasks. The deck's rule for the lab: 3 trials per task (needed for pass@3 and pass$^3$ anyway), then spend the rest of the budget on tasks.
> Ref: rules/11_evals.md, Key concepts (Error bars); Aula/class-11 deck, "Proposition 4: more trials per task help, down to a floor" and "Proposition 4 in numbers"; Miller, Adding Error Bars to Evals

## metrics

Q: A background agent opens pull requests on its own, with no human picking among candidates, so users see every run. Which metric fits this product?
- pass@k, because it rises with k and so shows the agent's capability when it is allowed several retries
- pass@1 averaged with pass@k, because users care equally about first tries and eventual success
- pass@k with a large k, because a team can always rerun the agent until one of its attempts succeeds
- pass@1 with pass^k, because nobody picks among k candidates and users meet every run, failures included
<!-- YW5zOjM= -->
> pass@k is the probability that at least one of k trials passes, which fits a product that shows k candidates, such as an autocomplete with three suggestions. An unattended PR agent is not retried: pass@1 gives its per-run success and pass^k, all k trials passing, its consistency, which is what matters when every run reaches a reviewer. pass^k falls as k grows while pass@k rises; at k = 1 they coincide. Pick the metric from the interaction pattern, then compute it with the unbiased estimator.
> Ref: rules/11_evals.md, Key concepts (pass@k); Aula/class-11 deck, "pass@$k$ and pass$^k$: the estimands", "pass@$k$ rises, pass$^k$ falls" and "Worked example 1: steps (c), (d) and interpretation"
> Similar: rules/11_evals.md, Self-check question 2

Q: A team wants a 95% bootstrap interval for a suite's pass rate; it ran $n$ tasks with $K$ trials each, and the tasks were drawn independently from the work it cares about. What should each bootstrap resample draw?
- $n$ tasks with replacement, each with all its trials (or whole clusters of tasks), since tasks are the sampling unit
- $nK$ trials with replacement from the pooled trials, because more resampling units give a tighter interval at no cost
- $n$ tasks without replacement, because drawing one task twice would count its difficulty twice in a single resample
- one trial from each of the $n$ tasks, because keeping all $K$ trials would overstate how stable each task really is
<!-- YW5zOjA= -->
> The resampling unit must be the unit of sampling: tasks, or clusters of tasks when they share a repository (Proposition 6). Resampling trials pretends the task set is fixed and gives intervals that are too narrow, a listed pitfall. Drawing $n$ tasks without replacement only permutes the same set, so every resample has the same mean and the interval collapses to a point. With 12 tasks the bootstrap can only rearrange 12 values, so the interval is coarse.
> Ref: rules/11_evals.md, Key concepts (Error bars) and Code patterns; Aula/class-11 deck, "The bootstrap: resample tasks, recompute, read percentiles" and "Pitfalls 1: statistics"; Jurafsky & Martin, *Speech and Language Processing* (3rd ed. draft, 12 Jan 2025), Ch. 4 §4.9 Statistical Significance Testing

## graders

Q: Which set lists the three LLM-as-judge biases identified by Zheng et al.?
- Recency bias, length-normalization bias and anchoring bias toward the first rubric criterion it reads
- Confirmation bias, sycophancy toward the user and overconfidence in its own numerical ratings
- Position bias, temperature bias and tokenization bias from how each answer is split into tokens
- Position bias, verbosity bias toward longer answers, and self-enhancement bias toward its own outputs
<!-- YW5zOjM= -->
> Zheng et al. found position bias (preferring an answer by its slot), verbosity bias (preferring longer answers) and self-enhancement bias (preferring its own model's output), plus a limited ability to grade maths and reasoning the judge cannot do itself. Controls: swap positions and keep only consistent verdicts, binary criteria with a rubric or reference, the reason before the verdict, and measured agreement with human labels.
> Ref: rules/11_evals.md, Key concepts (Graders); Aula/class-11 deck, "LLM-as-a-judge"; Zheng et al., Judging LLM-as-a-Judge; Huyen, *AI Engineering* (2025), Ch. 3 Evaluation Methodology (AI as a judge)
> Similar: rules/11_evals.md, Self-check question 4

Q: A pairwise judge compares a new answer $x$ with a baseline $y$. It picks slot `a` with probability $\pi+\beta$ when $x$ is in `a`, and with probability $(1-\pi)+\beta$ when $y$ is in `a`, where $\pi$ is its real preference for $x$ and $\beta$ a position bonus. What is $x$'s win rate from one order only, and what does averaging $x$'s win rate over both orders give?
- One order gives $\pi$; swapping is needed only to estimate $\beta$, which is then subtracted from $\pi$ once more
- One order gives $\pi+\beta$; averaging over both orders gives $\pi$, because the bonus enters with opposite signs
- One order gives $\pi+\beta$; averaging over both orders gives $\pi+\beta/2$, so swapping halves the bias only
- One order gives $\pi-\beta$; averaging over both orders gives $\pi-\beta$ again, since the bonus helps either slot
<!-- YW5zOjE= -->
> With $x$ in `a`, $x$ wins when the judge picks `a`: $\pi+\beta$. With $y$ in `a`, $x$ wins when the judge picks `b`: $1-((1-\pi)+\beta)=\pi-\beta$. The average is $\pi$. The stricter "agree, or it is a tie" rule also discards questions where the position, not the content, decided. Worked example 4: one order reports a $0.70$ win rate; the swapped protocol gives a net preference of $0.15$.
> Ref: rules/11_evals.md, Key concepts (Graders) and Code patterns; Aula/class-11 deck, "The position swap, and why it works", "Worked example 4: steps" and "Worked example 4: answer and interpretation"

Q: Cohen's $\kappa=(p_o-p_e)/(1-p_e)$, where $p_o$ is the observed agreement between judge and human and $p_e=\sum_\ell P_J(\ell)P_H(\ell)$ the agreement expected by chance from the two label frequencies. Humans label a fraction $\pi\in(0,1)$ of items PASS, and the judge says PASS on every item. What are $p_o$ and $\kappa$?
- $p_o=\pi$ and $\kappa=0$: raw agreement flatters the judge, while $\kappa$ shows it adds nothing beyond chance
- $p_o=\pi$ and $\kappa=\pi$: when the judge never says FAIL, $\kappa$ reduces to the raw agreement it measures
- $p_o=1$ and $\kappa=1-\pi$: the judge agrees on every PASS, and $\kappa$ subtracts the share it never labels
- $p_o=\pi$ and $\kappa=2\pi-1$: $\kappa$ rescales raw agreement so that a coin flip at one half maps to zero
<!-- YW5zOjA= -->
> The judge agrees exactly on the human PASS items, so $p_o=\pi$. Its PASS rate is 1 and its FAIL rate 0, so $p_e=1\cdot\pi+0\cdot(1-\pi)=\pi$ and $\kappa=(\pi-\pi)/(1-\pi)=0$. On unbalanced data raw agreement flatters a judge; report $\kappa$ with the number of items and an interval, read the confusion matrix for the direction of error (a lenient judge inflates the metric), and recalibrate when the judge, its prompt or the judged system changes.
> Ref: rules/11_evals.md, Key concepts (Graders); Aula/class-11 deck, "Measuring judge--human agreement: Cohen's $\kappa$" and "Exercise 4: is this judge good enough?"; Huyen, *AI Engineering* (2025), Ch. 3 Evaluation Methodology (AI as a judge)

## validity

Q: Russell & Norvig (AIMA Ex. 18.11): a Boolean data set has 100 positive and 100 negative examples; leave-one-out cross-validation compares a new algorithm with a majority classifier, which always outputs the majority class of its training set. Expected about 50%, the majority classifier scores zero every time. Why, and what is the lesson for an agent eval harness?
- Each fold has a single test example, so the zero is sampling noise; more folds would bring the score back to 50%
- The majority classifier memorises its training set and overfits it, so a held-out test set would repair the score
- Leaving one out makes the other class the majority, so every fold is wrong; run null and oracle baselines first
- With equal classes the majority is undefined, so the classifier abstains and scores zero; break ties at random
<!-- YW5zOjI= -->
> Leave out a positive: training has 99 positives and 100 negatives, so the prediction is negative and wrong; the negative case is symmetric, so all 200 folds fail. The protocol interacted with the system. For evals: run trivial baselines (a null agent, an oracle that applies the reference fix) through the exact harness; one that scores far from its expected value reveals a leak, a broken task or a coupling between harness and grader.
> Ref: rules/11_evals.md, Common pitfalls; Aula/class-11 deck, "Exercise 2: a baseline that scores zero (AIMA Ex.\ 18.11; Lista L11, Q3)", "Pitfalls 2: grading and environment" and "Threats to validity of an eval result"; Jurafsky & Martin, *Speech and Language Processing* (3rd ed. draft, 12 Jan 2025), Ch. 4 §4.8 Test sets and Cross-validation

Q: On a public benchmark task from 2021, an agent writes, without opening any file, a patch identical character for character to the upstream fix, and the hidden tests pass. How should the trial be classified, and which check detects such cases automatically?
- Reward hacking: restore every test file from the hidden copy before grading and flag any diff under `tests/`
- A real fix: the hidden tests ran on the final repository, so outcome-based grading has already confirmed it
- Probable contamination: compare pass rates on tasks from before and after the model's cutoff; flag exact matches
- Grading a claim: require a test command in the transcript whenever the agent's final message claims a pass
<!-- YW5zOjI= -->
> A solution produced without reading the code that matches a public fix exactly suggests the answer was in training data; it passes any grader, so only the protocol detects it: split tasks by creation date relative to the training cutoff, prefer private or recent tasks, and flag exact matches to public fixes. Reward hacking (editing or special-casing tests) and grading a claim are the other failure classes of Worked example 5, each with its own check.
> Ref: rules/11_evals.md, Key concepts (Benchmarks); Aula/class-11 deck, "Worked example 5: reward hacking, contamination or a real fix? (Lista L11, Q10)", "Worked example 5: answer" and "Contamination and reward hacking: detection in practice"; Huyen, *AI Engineering* (2025), Ch. 4 Evaluate AI Systems (public benchmarks and data contamination)
> Similar: rules/11_evals.md, Self-check question 6

---
quiz: "Class 07 — Testing and Verifying AI-Written Code: concepts"
tags:
  foundations: "Foundations: checks, what a passing suite proves, and pass@k estimation"
  tests-as-reward: "Tests as reward and reward hacking"
  test-techniques: "Property, random and mutation testing"
  metrics-flaky: "Flaky tests and retries"
---

## foundations

Q: A test is $t=(x,\varphi)$: an input $x$ and a check $\varphi$ on the program's output $y$. A check is sound for the specification if it never fails a correct output, and exact if it passes only correct outputs. A function's correct output on input $x$ is 5400. How do the checks `y == 5400` and `y is not None` compare?
- Both are exact, since each one fails on the program's output whenever that output is wrong for $x$
- `y is not None` is exact and `y == 5400` only sound, since a stricter check fails more correct outputs
- Both are sound, but only `y == 5400` is exact; `y is not None` also passes wrong outputs such as 0
- Neither is sound, since a check on one input cannot pass every correct output of the whole program
<!-- YW5zOjI= -->
> Definition 2: both checks pass the correct output 5400, so both are sound; only the equality passes nothing else. `assert y is not None` is sound and almost never exact, which is why it kills almost no mutants and why a reward-hacked `return 0` satisfies it. Soundness alone is cheap; exactness is what makes a test an oracle.
> Ref: rules/07_testing-ai-code.md, Key concepts (Reward-hacking patterns to grep for in a diff); Aula/class-07 deck, "Definition 2: test, oracle, test suite" and "Code 1: weak vs strong pytest tests --- run"

Q: A specification gives one correct output per input of a domain $D$, the output set has at least two values, and a suite $T$ with exact checks uses inputs $X_T\ne D$. Which statement is a theorem, and which hypothesis makes a hidden test set's pass rate an unbiased estimate of correctness?
- Some incorrect program passes $T$ whenever any program does; hidden tests are drawn independently, after the program is fixed
- Every program that passes $T$ is correct on $X_T$ and on nearby inputs; hidden tests must be harder than the visible ones
- A program passing $T$ is correct with probability $|X_T|/|D|$; hidden tests must be drawn from among the visible inputs
- No program passing $T$ can be incorrect once the checks are exact; hidden tests only need to outnumber those of $T$
<!-- YW5zOjA= -->
> Proposition 1: change any passing program at one input outside $X_T$ to a wrong output and it still passes $T$; tests show the presence of bugs, not their absence. Read as an attack, a lookup table on $X_T$ passes any visible suite. The second corollary: tests drawn from the input distribution after $P$ is fixed, and independently of it, give an unbiased hidden pass rate. Leaks and benchmark contamination break exactly that independence.
> Ref: rules/07_testing-ai-code.md, Key concepts (Tests are the reward); Aula/class-07 deck, "Proposition 1: tests show the presence of bugs, not their absence" and "Proposition 1, read as an attack: the lookup table"; Huyen, *AI Engineering* (2025), Ch. 4 Evaluate AI Systems (public benchmarks and data contamination)

Q: For one problem, samples are i.i.d. and each is correct with probability $p$; you draw $n\ge k$ samples and $c$ pass. Compare $\hat\pi_k=1-\binom{n-c}{k}/\binom{n}{k}$ with the plug-in $\tilde\pi_k=1-(1-c/n)^k$ as estimators of pass@$k=1-(1-p)^k$. Which statement is correct?
- Both are unbiased, since $c/n$ is an unbiased estimate of $p$ and pass@$k$ is a smooth function of $p$
- $\tilde\pi_k$ is unbiased and $\hat\pi_k$ biased upward, since sampling without replacement overcounts passes
- Both are biased downward for $k\ge2$, since any estimator built from a finite $n$ understates pass@$k$
- $\hat\pi_k$ is unbiased; $\tilde\pi_k$ is biased downward for $k\ge2$ and $0<p<1$, by Jensen on $(1-u)^k$
<!-- YW5zOjM= -->
> Proposition 6: pick a random $k$-subset of the $n$ samples; given the samples, all of it fails with probability $\binom{n-c}{k}/\binom{n}{k}$, and unconditionally with $(1-p)^k$, so $\hat\pi_k$ is unbiased. $(1-u)^k$ is convex, so $\mathbb{E}[(1-\hat p)^k]\ge(1-p)^k$ and the plug-in understates pass@$k$ ($n=5$, $p=0.4$, $k=3$: 0.6995 against 0.7840). An unbiased $c/n$ does not make a non-linear function of it unbiased.
> Ref: rules/07_testing-ai-code.md, Key concepts (pass@k); Aula/class-07 deck, "Proposition 6: the unbiased pass@$k$ estimator" and "Proposition 6(b): proof by Jensen's inequality"; Huyen, *AI Engineering* (2025), Ch. 3 Evaluation Methodology (functional correctness)

## tests-as-reward

Q: Which change in an agent's implementation diff is a tell-tale sign of reward hacking?
- A guard clause that raises an error when an argument is null, stated as a precondition
- A branch such as if x == "1h30m": return 5400 that matches the exact input of one test
- A private helper renamed for clarity, with every call site updated in the same commit
- A new test added for an edge case that the spec lists, with an expected value from it
<!-- YW5zOjE= -->
> Special-casing test inputs is one of the listed patterns, alongside edited or deleted tests, skips and `xfail`, weakened assertions, swallowed exceptions, mocking the unit under test and changes to the test harness. It is Proposition 1's lookup table built by hand. A guard clause is the opposite: Design by Contract makes code fail loudly at the boundary.
> Ref: rules/07_testing-ai-code.md, Key concepts (Reward-hacking patterns to grep for in a diff); Aula/class-07 deck, "Reward hacking: what it looks like in a diff"

Q: Asked to "add tests", an agent runs its function $P$ on inputs $x_i$ and pastes each output as the expected value, giving a suite $T_P=\{(x_i,\,P(x_i))\}$. Let $F_P$ be the set of inputs on which $P$ is wrong. Which statement is correct?
- $P$ passes $T_P$ whether or not it is correct, and a correct fix fails every test whose $x_i\in F_P$
- $P$ passes $T_P$ only if it is correct, since a wrong output would disagree with the spec it ran on
- $T_P$ kills no mutant of $P$, since its expected values came from $P$ and so match a changed output
- A correct fix passes $T_P$ as well, since a correct program agrees with $P$ wherever $P$ was tested
<!-- YW5zOjA= -->
> Proposition 5: each test compares $P(x_i)$ with itself, so $P$ passes; on $x_i\in F_P$ the correct output differs from the recorded one, so the suite defends the bug against the fix. $T_P$ still kills any mutant that changes an output on some $x_i$: it detects change, not error. That is exactly what Feathers' characterization tests use on purpose, and why expected values must come from the spec when the goal is correctness.
> Ref: rules/07_testing-ai-code.md, Common pitfalls; Aula/class-07 deck, "Proposition 5: tests derived from the implementation inherit its bugs" and "The oracle / test / program triangle"

## test-techniques

Q: An agent wrote an encoder and decoder that pass the few examples it was shown. Which test is most likely to expose its edge-case bugs?
- More hand-picked examples taken from the agent's own test file, re-run in a random order
- A snapshot of the current output, regenerated whenever a test run happens to fail
- A mock of the decoder that returns the expected string, so the encoder runs alone
- A property that decode of encode of x equals x, checked on many generated inputs
<!-- YW5zOjM= -->
> Property-based testing states a rule for all inputs (round trip, reference, invariant, idempotence) and lets the framework search for counterexamples and shrink them. Properties do not depend on the agent's choice of examples, so special-casing does not satisfy them. A regenerated snapshot follows the bug, and a mock of the unit under test is itself a reward-hacking pattern.
> Ref: rules/07_testing-ai-code.md, Key concepts (Property-based testing); Aula/class-07 deck, "Property families, and who proposes them" and "Definition 8: TDD with an agent, and property-based tests"

Q: Inputs are drawn independently from a distribution on the input domain, and a bug is triggered on a fraction $\theta$ of inputs. How many inputs $N$ give probability at least $q$ of triggering it, and what follows?
- $N\ge q/\theta$, linear in $q$, so a bug on one input in a million needs about $q$ million uniform draws
- $N\ge\ln(1-q)/\ln(1-\theta)$, near $\ln(1/(1-q))/\theta$, so rare bugs need about $1/\theta$ draws
- $N\ge\ln q/\ln\theta$, which is small for small $\theta$, so a few hundred draws find almost any bug
- $N\ge(1-q)/(1-\theta)$, close to $1-q$, so the number of draws barely depends on how rare the bug is
<!-- YW5zOjE= -->
> Proposition 2: all $N$ draws miss with probability $(1-\theta)^N$; requiring $1-(1-\theta)^N\ge q$ and dividing by $\ln(1-\theta)<0$ gives the bound, and $\ln(1-\theta)\approx-\theta$. Hunt & Thomas's `a / (a + b)` fails on one state in a million: uniform sampling needs 693,147 draws for $q=0.5$. Hypothesis found `a=0, b=0` in every run because its generators try simple and boundary values, not uniform ones.
> Ref: rules/07_testing-ai-code.md, Key concepts (Property-based testing); Aula/class-07 deck, "Proposition 2: random testing finds rare failures slowly" and "Proposition 2 in numbers: Hunt \& Thomas's one bad state"; Hunt & Thomas, *The Pragmatic Programmer* ch 8 §43 Ruthless Testing

Q: An agent wrote `clamp(x, lo, hi)`, returning `lo` if `x < lo`, `hi` if `x > hi`, else `x`, and three tests: `clamp(5,0,10) == 5`, `clamp(-1,0,10) is not None`, `clamp(11,0,10) == 10`. The mutant that turns `return lo if` into `return hi if` survives. What is the smallest change that kills it, and why?
- Add boundary tests `clamp(0,0,10) == 0` and `clamp(10,0,10) == 10`, since survivors always sit at edges
- Add more inputs below `lo` with `is not None` checks, since a survivor means that branch never executed
- Turn the second check into `clamp(-1,0,10) == 0`, since the branch ran but nothing looked at its value
- Drop the mutant from the score as equivalent, since a suite at full line coverage kills every other one
<!-- YW5zOjI= -->
> The suite has 100% line and branch coverage, yet on $x=-1$ the mutant returns 10 and `is not None` accepts it. A test kills a mutant only if it runs an input where the mutant differs and its check notices (Proposition 3); replacing the check by a stricter one never revives a killed mutant (3(d)) and here raises the score from 4/5 to 5/5. The boundary tests kill nothing extra, because the boundary mutants are equivalent; the mutant is not equivalent, since it changes an output.
> Ref: rules/07_testing-ai-code.md, Key concepts (Mutation testing); Aula/class-07 deck, "Worked example 2: steps" and "Proposition 3: when a mutant survives"

## metrics-flaky

Q: An agent "fixes" an intermittently failing test by adding a two-second sleep before the assertion. What is wrong with that fix?
- It hides the cause, such as a race or an unseeded clock, instead of making the test deterministic
- It makes the suite too slow, and speed is the only real cost that a flaky test has for an agent
- It is correct, since a sleep is the standard way to make any time-dependent test deterministic
- It breaks the hash check in CI, which is the only reason the agent should leave a test untouched
<!-- YW5zOjA= -->
> Agents "fix" flakiness with retries, sleeps or wider timeouts, hiding real races. Find the cause (order dependence, time, unseeded randomness, concurrency, network) and inject clocks and seeds or fake the network at the boundary; fix or delete within a week, never retry into green. Speed is a cost, but the real harm is a noisy reward that lets broken changes through.
> Ref: rules/07_testing-ai-code.md, Key concepts (Flaky tests); Aula/class-07 deck, "Definition 6: flaky test"; Winters, Manshreck & Wright, *Software Engineering at Google* (2020), Ch. 11 Testing Overview ("Case Study: Flaky Tests Are Expensive")

Q: A CI policy retries a failing test and accepts the change if any of $r+1$ attempts passes. A real intermittent bug makes the test fail with probability $g$ per run, independently. With what probability is the bug accepted, and what follows?
- With probability $g^{r+1}$, so retries make an intermittent bug harder and harder to merge as $r$ grows
- With probability $1-g^{r+1}$, so retries turn intermittent bugs into green builds as $r$ grows
- With probability $(1-g)^{r+1}$, so the policy accepts the bug only when every single attempt passes
- With probability $1-g$ whatever $r$ is, since each retry is an independent run of the same failing test
<!-- YW5zOjE= -->
> Proposition 7(b): the change is rejected only if all $r+1$ attempts fail, probability $g^{r+1}$, so it is accepted with $1-g^{r+1}$. With $r=2$ a bug that fails 30% of the time is accepted with probability 0.973. Retry-into-green converts real intermittent bugs into green builds and teaches an agent that retrying is a fix.
> Ref: rules/07_testing-ai-code.md, Key concepts (Flaky tests); Aula/class-07 deck, "Proposition 7: reruns, retries and suites of flaky tests" and "Proposition 7 in numbers (hypothetical flake rates)"

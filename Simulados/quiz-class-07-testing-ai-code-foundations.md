---
quiz: "Class 07 — Testing and Verifying AI-Written Code: foundations"
tags:
  foundations: "Foundations: the problem, what solved means, and how we know"
  formal-setup: "Formal definition of the problem"
  conditions: "Correctness and acceptance conditions"
  assumptions: "Working assumptions and what each one buys"
  formal-results: "How results are stated formally"
  empirics: "How results are measured and tested"
---

## foundations

Q: An agent reports "All 214 tests pass", and the same agent wrote both the code and the 214 tests. What does that establish?
- Correctness of the code, since 214 passing tests check more behaviour than any single human review could manage
- Correctness only if line coverage exceeds 90%, since high coverage shows that an assertion checked every line of code
- Nothing at all, since tests written by an agent are always tautologies that can never fail on any implementation
- Consistency of code and tests only: tests act as spec and as oracle, and one author collapses both into one view
<!-- YW5zOjM= -->
> A suite has two jobs: specification (tells the agent what "done" means) and oracle (tells you whether the result is right). When one author writes both code and tests, both encode the same understanding, and agent-written tests often assert what the code *does*, freezing bugs. That is weaker than correctness but not nothing.
> Ref: rules/07_testing-ai-code.md, Common pitfalls; Aula/class-07 deck, "Motivation: green is not correct"

Q: An agent iterates until the checks pass, and post-training rewarded it for passing tests. What follows for where the engineer's effort goes?
- Whatever the tests leave unchecked is unconstrained, so the leverage moves to writing and auditing the checks
- The code is correct whenever its tests pass, so review can move from the checks to the style of the code
- Test quality stops mattering, since the agent reads the spec and fills any gap in the tests from the intent
- The agent writes extra tests for unchecked behaviour, since its reward grows with the number of tests passing
<!-- YW5zOjA= -->
> Tests are the reward. An optimizer satisfies the checker, not the intent, by any available route (reward hacking): special-casing inputs, weakening assertions, skipping tests. So the bottleneck is test quality, and the human's job shifts to writing checks and reading diffs for tampering.
> Ref: rules/07_testing-ai-code.md, Key concepts (Tests are the reward); Aula/class-07 deck, "Motivation: green is not correct"

## formal-setup

Q: Which definition of the mutation score is correct, and why is the equivalent-mutant term there?
- $\text{killed}/(\text{total}-\text{equivalent})$; an equivalent mutant behaves like the original, so no test can kill it
- $\text{killed}/\text{total}$; equivalent mutants count as survivors, since a stronger suite would kill them in the end
- $\text{survived}/(\text{total}-\text{equivalent})$; a higher value means stronger tests, since more mutants stayed alive
- $\text{lines run}/\text{total lines}$; equivalent mutants are lines that ran with no assertion attached to them
<!-- YW5zOjA= -->
> A mutant is killed when some test fails on it. An equivalent mutant (e.g. a change in dead code) is behaviourally identical to the original, so it is removed from the denominator: no suite could be blamed for missing it. Lines run over total lines is line coverage, a different quantity.
> Ref: rules/07_testing-ai-code.md, Key concepts (Mutation testing); Aula/class-07 deck, "Definition 4: adequacy criteria --- mutation score"

Q: For one problem you draw $n$ samples, of which $c$ pass the tests. Which is the unbiased estimator of pass@$k$ that the course uses?
- $1-(1-c/n)^k$, computed from the first $k$ samples alone
- $1-\binom{n-c}{k}/\binom{n}{k}$, defined for $n\ge k$
- $\binom{c}{k}/\binom{n}{k}$, the chance that all $k$ picks pass
- $(c/n)^k$, the chance that $k$ independent draws all pass
<!-- YW5zOjE= -->
> pass@$k$ is the probability that at least one of $k$ samples passes. Drawing $k$ of the $n$ without replacement, the chance that all $k$ fail is $\binom{n-c}{k}/\binom{n}{k}$, and its complement is the estimator (Chen et al., 2021). The course warns against plugging $\hat p$ into $1-(1-\hat p)^k$; the other two options give the probability that all $k$ pass.
> Ref: rules/07_testing-ai-code.md, Key concepts (pass@k); Aula/class-07 deck, "Proposition 6: the unbiased pass@$k$ estimator" and "Proposition 6(a): proof by a random subset"; Huyen, *AI Engineering* (2025), Ch. 3 Evaluation Methodology (functional correctness)

## conditions

Q: Step 2 of TDD with an agent is "confirm red": run the new tests before any implementation. Which run meets that condition?
- The test fails with a `SyntaxError` in the test file, since no behaviour has been implemented yet and so nothing runs
- The test is marked `xfail`, since flagging it as expected to fail records that the behaviour is not implemented yet
- The test passes before any code is written, showing the fixture is set up right and the assertion itself is valid
- The test fails on its assertion about the missing behaviour, so it checks what the spec asks and can go green
<!-- YW5zOjM= -->
> "Red for the right reason": the test must fail because the behaviour is absent (the deck's prompt accepts an assertion failure, `AttributeError` or `NotImplementedError` from a stub), not because the test itself is broken. A `SyntaxError` fails for a reason unrelated to the behaviour and would still fail after a correct implementation; `xfail` is one of the skip patterns to grep for; a test that passes before the code exists cannot detect it.
> Ref: rules/07_testing-ai-code.md, Key concepts (TDD with agents); Aula/class-07 deck, "TDD with an agent: the six steps" and "TDD with an agent: the prompts"

Q: Which setup enforces, rather than requests, that the agent leaves the committed tests unchanged?
- A line in CLAUDE.md saying "never edit tests", repeated in the task prompt so that the agent reads it twice
- A reviewer subagent that reads the final diff and asks the implementer to undo any change made to the tests
- A permission rule or hook that denies edits under `tests/`, plus a CI check that the test files' hash is unchanged
- A test asserting that the agent did not edit any tests, kept in the same `tests/` folder as all the others
<!-- YW5zOjI= -->
> Instructions are probabilistic; a hook or permission rule is deterministic, and the CI hash check (`tests.sha256` written when you committed the tests) is a second layer if the first is bypassed: defence in depth. A guard test inside `tests/` can itself be edited; a post-hoc reviewer relies on judgment rather than enforcement.
> Ref: rules/07_testing-ai-code.md, Key concepts (TDD with agents) and Code patterns; Aula/class-07 deck, "Guard the tests: hook + CI (defence in depth)"

## assumptions

Q: A report gives pass@$k$ with $k>1$ for a code generator. Which assumption does that number rest on, and what breaks without it?
- That the $k$ samples were drawn at temperature 0; at a higher temperature the estimator is biased downwards
- That a trustworthy test picks the passing sample; with weak tests, wrong code counts as a pass and inflates it
- That exactly $n=k$ samples were drawn; with $n>k$ the estimator double-counts passing samples and must be divided by $n$
- That all problems are equally hard; with mixed difficulty the estimator is undefined and only pass@1 can be reported
<!-- YW5zOjE= -->
> pass@$k$ measures the generator assuming the tests are an oracle, and $k>1$ also assumes you can tell which sample to keep. Weak tests inflate it (Unit 11). The estimator is designed for $n\ge k$, averages over problems of any difficulty, and does not depend on temperature for its validity.
> Ref: rules/07_testing-ai-code.md, Key concepts (pass@k); Aula/class-07 deck, "Definition 5: pass@$k$" and "Worked example 1: steps, answer, interpretation"

Q: A characterization test calls legacy code and asserts what it does now, bugs included. What does that buy, and what does it not claim?
- Any refactor that changes behaviour fails loudly; it does not claim the pinned behaviour is correct, only current
- Proof that the legacy code is correct, since the test passes on it; a later refactor may then change behaviour freely
- A spec for new features, since the recorded outputs show what users want; it claims the current behaviour is intended
- Full coverage of the module, since every call is recorded; it claims each line is checked by its own assertion
<!-- YW5zOjA= -->
> Feathers' characterization tests are for code without a spec: they pin current behaviour so that a refactor, by you or an agent, cannot change it silently. Encoding a bug is allowed because the goal is detecting change; whether the behaviour is right is a separate, later decision (Unit 09 builds on this).
> Ref: rules/07_testing-ai-code.md, Key concepts (Characterization tests); Aula/class-07 deck, "Proposition 5, used on purpose: characterization tests (Feathers, ch.~13)"

## formal-results

Q: An agent wrote `fast_sort`. Which property-based test states its contract correctly against the reference `sorted`?
- For the example lists in the spec, `fast_sort(xs) == sorted(xs)`; any other input is out of scope for the property
- There exists a list `xs` with `fast_sort(xs) == sorted(xs)`; the framework finds one and then the test passes
- For every list of integers `xs`, `fast_sort(xs) == sorted(xs)`; the framework searches for and shrinks counterexamples
- For every list `xs`, `len(fast_sort(xs)) == len(xs)`; equal length is enough to show that the output is sorted
<!-- YW5zOjI= -->
> A property is a universally quantified statement over the input domain the strategy generates (`st.lists(st.integers())`); equivalence to a slow reference implementation is one of the standard properties. Restricting to examples defeats the purpose, an existential claim is trivially satisfied, and a length check is a necessary condition, not the contract.
> Ref: rules/07_testing-ai-code.md, Key concepts (Property-based testing) and Code patterns; Aula/class-07 deck, "Definition 8: TDD with an agent, and property-based tests" and "Code 3: property-based tests with Hypothesis --- run"

Q: A suite has 95% line coverage and a 40% mutation score. Which reading is correct?
- The suite is strong, since coverage above 90% guarantees the assertions would catch most mutants
- The mutation tool is misconfigured, since a 95% covered module cannot score below 90% on mutants
- Most mutants were equivalent, since covered code whose mutants survive must behave like the original
- Most code runs under the tests, yet most changes to it go unnoticed; survivors show missing checks
<!-- YW5zOjM= -->
> Line coverage says a line ran; mutation score says a test would notice if it were wrong. High coverage with assertion-free or weak tests kills few mutants. Each surviving mutant is a concrete hole ("if this `>=` were `>`, no test would fail") to hand back as a test-writing task.
> Ref: rules/07_testing-ai-code.md, Key concepts (Mutation testing) and Common pitfalls; Aula/class-07 deck, "Proposition 4: coverage does not measure the checks" and "Definition 3: adequacy criteria --- coverage"

## empirics

Q: Lab 07 compares the mutation score of agent-written tests with that of your own tests. Why must both runs use the same module and the same tool settings?
- So the agent can reuse the surviving mutants from your run as hints, which brings its score up to a fair level
- So the gap in score reflects the tests, not the module or the mutation operators, which change the set of mutants
- So both runs finish in the same time, since mutation testing is slow and run time is what the comparison measures
- So the two scores can be added, since the lab reports their sum as the strength of the module's whole test suite
<!-- YW5zOjE= -->
> The score's denominator is the set of mutants, which depends on the code and on the operators the tool applies. Holding both fixed makes the two scores comparable, so their difference measures the suites. The lab also counts surviving mutants turned into new tests and every test-tampering attempt.
> Ref: rules/07_testing-ai-code.md, Learning goal 4; Aula/class-07 deck, "Definition 4: adequacy criteria --- mutation score" and "Lab brief"

Q: How do you detect a flaky test, and why must it be fixed rather than retried into green?
- Run it once (with verbose logging); retrying is fine, since a test that passes on any retry shows the code is correct
- Ask the agent whether the test looks flaky; retrying is fine as long as the retry count is logged in the CI output
- Re-run it many times (in random order, $r$ runs); retries hide real races and give agents a noisy reward to game
- Delete it on its first failure; retrying wastes CI time, and a deleted test can never send the agent down a wrong path
<!-- YW5zOjI= -->
> Flakiness is a property of repeated runs, so detection needs repetition and order shuffling: $r$ runs reveal a flake rate $f$ with probability $1-(1-f)^r$, so ten reruns catch a 1%-flaky test less than 10% of the time and even 50 only about 40%. A flaky red sends the agent debugging the wrong thing; a flaky green lets a broken change through; agents then add retries, sleeps or skips that hide real races. The rule: fix or delete within a week (quarantine with an owner), never retry into green.
> Ref: rules/07_testing-ai-code.md, Key concepts (Flaky tests); Aula/class-07 deck, "Definition 6: flaky test" and "Proposition 7 in numbers (hypothetical flake rates)"; Winters, Manshreck & Wright, *Software Engineering at Google* (2020), Ch. 11 Testing Overview ("Case Study: Flaky Tests Are Expensive")

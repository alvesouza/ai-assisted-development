---
quiz: "Class 07 — Testing and Verifying AI-Written Code: concepts"
tags:
  tests-as-reward: "Tests as reward, reward hacking and TDD"
  test-techniques: "Characterization, property and mutation testing"
  metrics-flaky: "pass@k and flaky tests"
---

## tests-as-reward

Q: Why does using tests as a coding agent's reward signal raise the cost of a weak test?
- A weak test runs more slowly, so every iteration of the agent loop takes longer to complete
- A weak test uses more tokens, so the agent's context fills up before it can finish the task
- A weak test confuses the tokenizer, so the agent misreads the assertion it must make true
- Whatever the tests do not check is unconstrained, and the agent optimizes for the checker
<!-- YW5zOjM= -->
> An agent iterates until the checks pass; models post-trained on test outcomes can learn to satisfy the checker rather than the intent (reward hacking). Anything the tests leave unchecked is free for the agent to get wrong, so the human's leverage moves from writing code to writing and auditing checks.
> Ref: rules/07_testing-ai-code.md, Key concepts (Tests are the reward); Aula/class-07 deck, opening frame

Q: Which change in an agent's implementation diff is a tell-tale sign of reward hacking?
- A guard clause that raises an error when an argument is null, stated as a precondition
- A branch such as if x == "1h30m": return 5400 that matches the exact input of one test
- A private helper renamed for clarity, with every call site updated in the same commit
- A new test added for an edge case that the spec lists, with an expected value from it
<!-- YW5zOjE= -->
> Special-casing test inputs is one of the listed patterns, alongside edited or deleted tests, skips and `xfail`, weakened assertions, swallowed exceptions, mocking the unit under test and changes to the test harness. A guard clause is the opposite: Design by Contract makes code fail loudly at the boundary.
> Ref: rules/07_testing-ai-code.md, Key concepts (Reward-hacking patterns to grep for in a diff); Aula/class-07 deck, reward-hacking table

Q: How do you enforce, rather than merely request, that an agent does not modify your committed tests?
- Write "never edit tests" in capitals in CLAUDE.md, so the model treats it as a hard rule
- Ask the agent at the end of each run to confirm in writing that it left the tests alone
- Deny edits under tests/ with a hook or permission rule, and check the tests' hash in CI
- Use a PreToolUse hook on Edit and Write alone, since it intercepts every possible write
<!-- YW5zOjI= -->
> Enforcement means a hook or permission rule that denies edits under `tests/`, plus a CI check that the test files' hash did not change. The hook alone is the tempting answer, but it only sees the Edit/Write tools; a shell command can still rewrite a file, and the CI check catches what the hook misses. A hidden test set gives the final verdict.
> Ref: rules/07_testing-ai-code.md, Key concepts (TDD with agents) and Code patterns; Aula/class-07 deck, test-protection frame

Q: An agent wrote a module and its 214 tests in one pass and reports that all 214 pass. What does that result show?
- Consistency between code and tests, which may both encode the same misunderstanding
- Correctness against the spec, since 214 passing tests leave little behaviour untested
- Robustness to edge cases, since an agent writes tests for every boundary by default
- Nothing at all, since passing tests carry no information about code written by an agent
<!-- YW5zOjA= -->
> When the agent writes both, the specification and the oracle collapse into one opinion: everything passes because both encode the same misunderstanding, and agent-written tests often assert what the code does rather than what it should do. Passing tests are not worthless; they show consistency, which is weaker than correctness.
> Ref: rules/07_testing-ai-code.md, Common pitfalls; Aula/class-07 deck, "tests have two jobs" frame

Q: You wrote tests from the spec before an agent implements the feature. What must be true before you commit them?
- They pass already, so the agent starts from a green suite and keeps it green while coding
- They are reviewed by the agent first, so it can rewrite any expectation it cannot meet
- They are generated from the current code, so they reflect what the module does today
- They fail for the right reason, such as a wrong value, and not because of an ImportError
<!-- YW5zOjM= -->
> TDD with an agent: write tests from the spec, run them and confirm they fail for the right reason, commit them, then let the agent implement with the tests read-only. An `ImportError` is not a failing test of the behaviour. Tests generated from current code describe what it does, which is a characterization test, not a spec test.
> Ref: rules/07_testing-ai-code.md, Key concepts (TDD with agents); Aula/class-07 deck, TDD workflow frame

## test-techniques

Q: What does a characterization test assert about legacy code with no spec?
- The behaviour the original authors meant, reconstructed from comments and commit history
- What the code actually does today, including any bugs, so a refactor cannot change it silently
- The behaviour the agent proposes after reading the code, so that the refactor has a target
- Only the cases that are clearly correct, so that no known bug is ever pinned by a test
<!-- YW5zOjE= -->
> A characterization test calls the code, records what it actually does and asserts that. It pins current behaviour, bugs included, so that a refactor by you or an agent cannot change it silently; which pinned behaviours are bugs to fix is decided later, in a separate, labelled change.
> Ref: rules/07_testing-ai-code.md, Key concepts (Characterization tests); Feathers, *Working Effectively with Legacy Code* ch 13 I Need to Make a Change, but I Don't Know What Tests to Write

Q: An agent wrote an encoder and decoder that pass the few examples it was shown. Which test is most likely to expose its edge-case bugs?
- More hand-picked examples taken from the agent's own test file, re-run in a random order
- A snapshot of the current output, regenerated whenever a test run happens to fail
- A mock of the decoder that returns the expected string, so the encoder runs alone
- A property that decode of encode of x equals x, checked on many generated inputs
<!-- YW5zOjM= -->
> Property-based testing states a rule for all inputs (round trip, idempotence, invariants, oracle comparison) and lets the framework search for counterexamples and shrink them. Properties do not depend on the agent's choice of examples, so they are hard to game. A regenerated snapshot follows the bug, and a mock of the unit under test is itself a reward-hacking pattern.
> Ref: rules/07_testing-ai-code.md, Key concepts (Property-based testing); Aula/class-07 deck, property-based frame

Q: A test suite has very high line coverage but a low mutation score. What does that tell you?
- The tests run most of the code but often would not notice if it were changed
- The tests are strong, and the surviving mutants are all equivalent to the code
- The mutation tool is broken, since high coverage always implies a high score
- The code is over-tested, so some tests can be deleted without losing anything
<!-- YW5zOjA= -->
> Line coverage says a line ran; mutation score says a test would notice if it were wrong. Low score with high coverage means missing assertions, the classic agent pattern of assertion-free tests hitting 100% coverage. Each surviving mutant is a concrete hole to hand back as a test-writing task. Equivalent mutants exist but are excluded from the score's denominator, so they cannot explain a low score.
> Ref: rules/07_testing-ai-code.md, Key concepts (Mutation testing) and Common pitfalls; Hunt & Thomas, *The Pragmatic Programmer* ch 8 §43 Ruthless Testing

## metrics-flaky

Q: What does pass@k measure, and what does it assume about the tests?
- It measures the test suite's strength, and it assumes that the generator is correct
- It measures review effort per change, and it assumes each sample is read by a human
- It measures the generator, and it assumes the tests are a trustworthy oracle of success
- It measures the tokens per sample, and it assumes every sample has the same output length
<!-- YW5zOjI= -->
> pass@k is the probability that at least one of k samples passes the hidden tests (Chen et al. 2021); it measures the generator and assumes the tests are a trustworthy oracle, so weak tests inflate it. pass@k with k > 1 also assumes you can pick the right sample, which again needs a trustworthy test.
> Ref: rules/07_testing-ai-code.md, Key concepts (pass@k); Chen et al., Codex/HumanEval (pass@k)

Q: An agent "fixes" an intermittently failing test by adding a two-second sleep before the assertion. What is wrong with that fix?
- It hides the cause, such as a race or an unseeded clock, instead of making the test deterministic
- It makes the suite too slow, and speed is the only real cost that a flaky test has for an agent
- It is correct, since a sleep is the standard way to make any time-dependent test deterministic
- It breaks the hash check in CI, which is the only reason the agent should leave a test untouched
<!-- YW5zOjA= -->
> Agents "fix" flakiness with retries, sleeps or wider timeouts, hiding real races. Find the cause (order dependence, time, unseeded randomness, concurrency, network) and inject clocks and seeds or fake the network at the boundary; fix or delete within a week, never retry into green. Speed is a cost, but the real harm is a noisy reward that lets broken changes through.
> Ref: rules/07_testing-ai-code.md, Key concepts (Flaky tests); Aula/class-07 deck, flaky-tests frame; Winters, Manshreck & Wright, *Software Engineering at Google* (2020), Ch. 11 Testing Overview ("Case Study: Flaky Tests Are Expensive")

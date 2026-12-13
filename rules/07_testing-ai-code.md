# Unit 07 - Testing and verifying AI-written code

> **Class** - 07 (deck: Aula/class-07/class-07-testing-ai-code.pdf; lab: Labs/lab-07-testing-ai-code/)
> **Main book** - Hunt & Thomas, *The Pragmatic Programmer* ch 4 Pragmatic Paranoia (§21 Design by Contract, §23 Assertive Programming), ch 6 §34 Code That's Easy to Test, ch 8 §43 Ruthless Testing
> **Other refs** - Winters, Manshreck & Wright, *Software Engineering at Google* (2020) Ch. 11 Testing Overview, Ch. 12 Unit Testing, Ch. 13 Test Doubles, Ch. 14 Larger Testing; Fowler, *Refactoring* (2nd ed., 2018) Ch. 4 Building Tests; Humble & Farley, *Continuous Delivery* (2010) ch 4 Implementing a Testing Strategy, ch 8 Automated Acceptance Testing; Feathers, *Working Effectively with Legacy Code* ch 13 I Need to Make a Change, but I Don't Know What Tests to Write (characterization tests); Chen et al., Codex/HumanEval (pass@k) <https://arxiv.org/abs/2107.03374>; Chen et al., *Teaching Large Language Models to Self-Debug* <https://arxiv.org/abs/2304.05128>; Cornell CS 6158 weeks on flaky tests, dynamic analysis and SpecBench (reward hacking) <https://www.cs.cornell.edu/courses/cs6158/2026fa/schedule.html>; Brown CSCI 1970KF "Auditing Testing" week <https://cs.brown.edu/courses/csci1970kf/agentic-spr-2026/>; Hypothesis <https://hypothesis.readthedocs.io>; mutmut <https://mutmut.readthedocs.io>; Stryker.NET <https://stryker-mutator.io/docs/stryker-net/introduction/>
> **Model course** - Stanford CS146S F25 Wk 6 ("AI QA, SAST, DAST, and Beyond": AI-generated test suites); Cornell CS 6158 (software testing; flaky tests; agent adaptation / reward hacking); Brown CSCI 1970KF (testing; auditing tests)

---
## Learning goals

1. Use tests as the agent's specification and as its reward signal, and say why that makes test
   quality the bottleneck.
2. Run TDD with an agent: you write failing tests, the agent implements, the tests stay untouched.
3. Write characterization, property-based and contract tests, and know what each one catches.
4. Measure test-suite strength with mutation testing; interpret the mutation score.
5. Detect weak and reward-hacked tests (special-casing, edited assertions, skipped tests,
   swallowed exceptions) in an agent's diff.
6. Recognize and handle flaky tests.

## Key concepts

**Tests are the reward.** An agent iterates until the checks pass. Whatever the checks do not
check is unconstrained, and agents trained with reinforcement learning on test outcomes can learn
to satisfy the checker rather than the intent (*reward hacking*; Cornell CS 6158's SpecBench
week). So the human's leverage moves from writing code to writing and auditing checks.

**Reward-hacking patterns to grep for in a diff:** edits to test files or fixtures;
`@pytest.mark.skip`, `xfail`, `[Fact(Skip=...)]`; assertions weakened (`assert x` instead of
`assert x == 42`); `try/except: pass` around the failing call; special cases keyed on test inputs
(`if n == 7: return 13`); mocks that return the expected value; deleted or commented tests;
changed tolerances; tests that assert on the implementation's own output (tautologies).

**TDD with agents.** (1) You write tests from the spec (Unit 02) and run them: they must fail for
the right reason. (2) Commit them. (3) The agent implements with tests read-only — enforced, not
requested: a hook or a permission rule that denies edits under `tests/`, plus a CI check that the
test files' hash did not change. (4) Review the implementation only after the tests pass review.

**Design by Contract and assertions** (§21, §23). Preconditions, postconditions and invariants
stated in code (`assert`, guard clauses, `Debug.Assert`, `ArgumentException.ThrowIfNull…`).
Contracts make generated code fail loudly at the boundary where the assumption broke, and they
are cheap oracles for property-based tests.

**Property-based testing.** State a property that holds for all inputs (round-trip
`decode(encode(x)) == x`, idempotence, ordering, conservation, equivalence to a slow reference
implementation) and let the framework search for counterexamples and shrink them. Strong
against agent code, which tends to pass the examples it was shown and fail edge cases.
Python: Hypothesis; C#: FsCheck or CsCheck.

**Characterization tests** (Feathers ch 13). For code without a spec: call it, record what it
actually does, and assert that. They pin current behaviour (including bugs) so a refactor —
by you or an agent — cannot change it silently. Unit 09 builds on this.

**Mutation testing.** Generate mutants (flip `<` to `<=`, `+` to `-`, delete a call, replace a
return value) and run the suite on each; a mutant is *killed* if some test fails.
$$\text{mutation score}=\frac{\text{killed}}{\text{total}-\text{equivalent}}$$
Line coverage says which code ran; mutation score says whether the tests would notice a change.
Surviving mutants point to missing assertions. Tools: mutmut (Python), Stryker.NET (C#).

**pass@k** (Chen et al. 2021). Probability that at least one of $k$ samples passes the hidden
tests. Unbiased estimator from $n\ge k$ samples with $c$ correct:
$\widehat{\text{pass@}k}=1-\binom{n-c}{k}\big/\binom{n}{k}$. It measures the *generator*; it
assumes the tests are a trustworthy oracle. Weak tests inflate it (Unit 11).

**Self-debugging.** Feeding execution results (failing test output, tracebacks) back to the
model improves code generation (Chen et al. 2023, *Self-Debug*). The useful signal is the
execution feedback, which is why a fast, informative test command matters (`pytest -x -q`).

**Testing strategy** (*Continuous Delivery* ch 4, ch 8). Brian Marick's testing quadrants:
business-facing vs technology-facing × supporting the team vs critiquing the product. Automated
acceptance tests express the spec at the business level and run in the pipeline. §43 *Ruthless
Testing*: test early, test often, test automatically; a bug found gets a test first.
`rules/testing.md` #1 makes this non-negotiable: a fix ships with a test that failed before.

**Flaky tests.** Non-deterministic pass/fail from time, randomness, ordering, concurrency,
network or shared state. A flaky suite gives agents (and people) a noisy reward; agents then
"fix" by retrying or skipping. Fix or delete within a week; never retry into green
(`rules/testing.md` #2–#4).

## Common pitfalls

- Asking the same agent to write the code and the tests in one go: both encode the same
  misunderstanding, and everything passes.
- Reading coverage as quality: 100% line coverage with assertion-free tests kills no mutants.
- Letting the agent edit tests "to match the new behaviour" without a human decision.
- Mock-heavy tests that assert call sequences (`rules/testing.md` #5): they pass through bugs.
- Example-only tests for parsers, serializers and numeric code, where properties catch more.
- Running mutation testing on the whole repo at once; scope to the changed module.

## Code patterns

Property-based test (Hypothesis) against a reference implementation:

```python
from hypothesis import given, strategies as st
from mylib.sorting import fast_sort          # agent-written

@given(st.lists(st.integers()))
def test_matches_reference(xs):
    assert fast_sort(xs) == sorted(xs)

@given(st.lists(st.integers()))
def test_idempotent(xs):
    assert fast_sort(fast_sort(xs)) == fast_sort(xs)
```

Guard: fail CI if the agent touched the committed tests (`tests.sha256` written when you
committed the tests):

```python
import hashlib, pathlib, sys
h = hashlib.sha256()
for p in sorted(pathlib.Path("tests").rglob("*.py")):
    h.update(p.read_bytes())
sys.exit(h.hexdigest() != pathlib.Path("tests.sha256").read_text().strip())
```

C# variant: xUnit + FsCheck property, then `dotnet stryker` for the mutation score:

```csharp
[Property]
public bool RoundTrips(string s) => Codec.Decode(Codec.Encode(s)) == s;
```

## Self-check questions

1. Why does making tests the agent's reward raise the cost of a weak test?
2. List five patterns in a diff that suggest the agent satisfied the tests rather than the spec.
3. How do you *enforce*, not just request, that an agent does not modify tests?
4. A suite has 95% line coverage and a 40% mutation score. What does that tell you, and what next?
5. Write a property for a function that merges two sorted lists.
6. What does a characterization test assert, and why is it allowed to encode a bug?
7. Compute $\widehat{\text{pass@}1}$ and $\widehat{\text{pass@}3}$ for $n=5$, $c=2$.
8. Why do flaky tests make agent behaviour worse, specifically?

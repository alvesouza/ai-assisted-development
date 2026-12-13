# Unit 09 - Debugging, refactoring and legacy code with AI

> **Class** - 09 (deck: Aula/class-09/class-09-legacy-refactoring.pdf; lab: Labs/lab-09-legacy-refactoring/)
> **Main book** - Feathers, *Working Effectively with Legacy Code*: ch 1 (Changing Software), ch 2 (Working with Feedback), ch 3 (Sensing and Separation), ch 4 (The Seam Model), ch 13 (I Need to Make a Change, but I Don't Know What Tests to Write), ch 16 (I Don't Understand the Code Well Enough to Change It), ch 22 (I Need to Change a Monster Method and I Can't Write Tests for It), ch 25 (Dependency-Breaking Techniques)
> **Other refs** - Fowler, *Refactoring* (2nd ed., 2018) Ch. 1 Refactoring: A First Example, Ch. 2 Principles in Refactoring, Ch. 3 Bad Smells in Code, Ch. 6 A First Set of Refactorings, Ch. 10 Simplifying Conditional Logic; Winters, Manshreck & Wright, *Software Engineering at Google* (2020) Ch. 15 Deprecation, Ch. 22 Large-Scale Changes; Ousterhout, *A Philosophy of Software Design* (2nd ed., 2021) Ch. 16 Modifying Existing Code; Hunt & Thomas, *The Pragmatic Programmer* (1st ed.), ch 3 §18 Debugging, ch 6 §31 Programming by Coincidence, §33 Refactoring; Ford, Richards, Sadalage & Dehghani, *Software Architecture: The Hard Parts*, ch 4 (Architectural Decomposition), ch 5 (Component-Based Decomposition Patterns). Web: SWE-bench https://arxiv.org/abs/2310.06770 · Agentless https://arxiv.org/abs/2407.01489 · OpenHands https://arxiv.org/abs/2407.16741 · whole-project code translation (Cornell CS 6158 reading) https://arxiv.org/abs/2412.08035 · Spotify, *From Migration Scripts to Agent Fleets* https://engineering.atspotify.com/2025/11/spotifys-background-coding-agent-part-1 · Fowler's refactoring catalogue https://refactoring.com (online catalogue of the book's refactorings)
> **Model course** - Cornell CS 6158 (code translation, dynamic analysis / fault localization weeks); Berkeley CS294/194-196 F24 (Graham Neubig, *Agents for Software Development: SWE-agent, OpenHands*); CS146S has no legacy unit (gap (b) in the syllabus research)

---

## Learning goals

- Reproduce, localize and fix a bug with an agent, SWE-bench style: issue text in, patch
  plus regression test out.
- Explain Feathers' definition of legacy code (code without tests) and why it matters more
  when an agent is the one editing.
- Put an untested module under **characterization tests** before any agent refactor.
- Find and use **seams** to break dependencies so code can run in a test harness.
- Plan a large migration or translation as many small, verifiable, mechanical changes.

## Key concepts

**Legacy code = code without tests** (Feathers' preface and ch 1). Four reasons to change
code: add a feature, fix a bug, improve design, optimize resources. Refactoring is the one
that must preserve behaviour, so it needs a way to detect behaviour change.

**Edit and Pray vs Cover and Modify** (ch 2). Agents make "edit and pray" cheap and fast,
which is exactly why the feedback loop must come first: fast unit tests that tell you in
seconds whether behaviour changed.

**The legacy code change algorithm** (Feathers): (1) identify change points; (2) find test
points; (3) break dependencies; (4) write tests; (5) make changes and refactor. Steps 1–2
are where an agent's code search helps most; steps 3–4 are where it needs the most
supervision.

**Sensing and separation** (ch 3). You break dependencies to *sense* (observe values the
code computes) and to *separate* (run code apart from databases, clocks, network).

**Seams** (ch 4). A seam is a place where you can alter behaviour without editing in that
place; every seam has an **enabling point** where you choose which behaviour runs. Kinds:
object seams (substitute an object through an interface or virtual method), link seams,
preprocessing seams. In C#, the usual seams are constructor-injected interfaces, virtual
methods (Subclass and Override Method) and injected `TimeProvider` for time.

**Characterization tests** (ch 13). A test that records what the code *does*, not what it
should do: call it, assert a deliberately wrong value, read the failure, and write the
actual value into the assertion. They pin behaviour so an agent refactor that changes it
fails loudly. Approval/snapshot tests are the bulk form.

**Understanding unknown code** (ch 16): notes and sketches, listing markup, scratch
refactoring (refactor freely to learn, then throw it away), delete unused code. An agent
is good at the first three on request; ask it for a map, not a rewrite.

**Monster methods** (ch 22). Use automated (tool-verified) refactorings, extract small
pieces with low risk first, introduce sensing variables, and prefer "extract what you know".
Agents must use the same discipline: one refactoring per step, tests green after each.

**Dependency-breaking techniques** (ch 25), the catalogue to ask an agent for by name:
Extract Interface, Parameterize Constructor, Subclass and Override Method, Extract and
Override Call, Introduce Static Setter, Adapt Parameter, Break Out Method Object,
Encapsulate Global References, Replace Global Reference with Getter.

**Debugging with an agent** (PP §18): reproduce first, make the failure deterministic, read
the error, binary-search the change (`git bisect`), explain the bug to someone (rubber
ducking, now with a model), and fix the cause, not the symptom. PP §31 *Programming by
Coincidence* is the core risk: an agent's fix that makes the test pass without a reason.

**SWE-bench and its descendants.** SWE-bench builds tasks from real GitHub issues and the
tests of the PRs that resolved them; a patch counts as solved if the fail-to-pass tests now
pass and the pass-to-pass tests still pass. **Agentless** shows a simple non-agentic
pipeline: hierarchical *localize* (files → classes/functions → edit lines), *repair*
(sample candidate patches), *validate* (reproduction and regression tests, then rank).
**OpenHands** is an open platform for agents that act through code execution, shell and
browser. Lesson: localization quality often decides success.

**Large migrations.** *The Hard Parts* ch 4 contrasts component-based decomposition with
tactical forking; ch 5 gives the component-based patterns: identify and size components, gather common domain components, flatten components,
determine component dependencies, create component domains, create domain services.
At fleet scale (Spotify's background agents), migrations become many small agent PRs, each
gated by build and tests. Cornell CS 6158 papers show whole-project translation is still
hard; validate with differential tests (old vs new on the same inputs).

## Common pitfalls

- Letting the agent refactor before any characterization test exists.
- Accepting a "fix" without a test that fails before and passes after (`rules/testing.md` #1).
- Agent changes tests and code in the same step, so the test no longer pins old behaviour.
- One giant agent diff mixing rename, extract and behaviour change; review becomes impossible.
- Mocking everything to get a class into a harness, then asserting on call sequences.
- Translating code line by line and trusting it because it compiles.
- Reading the agent's confident explanation of unknown code as fact; verify against runs.

## Code patterns

Characterization test with xUnit (C#):

```csharp
[Fact]
public void Invoice_total_for_legacy_discount_case()
{
    var calc = new InvoiceCalculator(new FixedTaxTable());
    var total = calc.Total(LegacyFixtures.OrderWithCouponAndBackorder());
    Assert.Equal(118.37m, total);   // value recorded from the current behaviour
}
```

Parameterize Constructor to create a seam for time (C#):

```csharp
public sealed class LateFeePolicy(TimeProvider clock)
{
    public LateFeePolicy() : this(TimeProvider.System) { }   // keeps old callers working
    public bool IsLate(DateTimeOffset due) => clock.GetUtcNow() > due;
}
// Test: new LateFeePolicy(new FakeTimeProvider(start)) from Microsoft.Extensions.TimeProvider.Testing
```

Differential test for a translated function (Python):

```python
from hypothesis import given, strategies as st
from legacy import price as old_price
from rewritten import price as new_price

@given(st.integers(0, 10_000), st.sampled_from(["A", "B", "C"]))
def test_same_behaviour(qty, tier):
    assert new_price(qty, tier) == old_price(qty, tier)
```

## Self-check questions

1. Why is "code without tests" a more useful definition of legacy code than "old code"?
2. Name the five steps of Feathers' legacy code change algorithm and where an agent helps.
3. What is a seam's enabling point? Give one for an object seam in C#.
4. How do you write a characterization test for a method whose correct output you do not know?
5. In SWE-bench, what is the difference between fail-to-pass and pass-to-pass tests?
6. Why does Agentless localize hierarchically before generating patches?
7. Which dependency-breaking technique would you ask for to test a method that calls
   `DateTime.Now` and a static database helper?
8. How would you validate an agent's translation of a module into another language?

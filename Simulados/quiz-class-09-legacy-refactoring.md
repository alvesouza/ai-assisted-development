---
quiz: "Class 09 — Debugging, Refactoring and Legacy Code with AI: concepts"
tags:
  legacy-basics: "Legacy code and the change algorithm"
  seams-tests: "Seams and characterization tests"
  debugging: "Debugging and SWE-bench"
  migrations: "Large migrations and translation"
---

## legacy-basics

Q: What is Michael Feathers' working definition of legacy code?
- Code written in an outdated language or framework that the current team no longer actively maintains
- Code older than a few release cycles whose original authors have left the team or the company
- Code without tests, whatever its age or language, because no feedback loop detects behaviour change
- Code that an agent did not generate and that therefore lacks the documentation an agent expects
<!-- YW5zOjI= -->
> Feathers defines legacy code as code without tests; age and language do not matter. Without tests nothing tells you, in seconds, whether a change altered behaviour, and that matters even more when a fast, confident agent is the one editing. Old code with a good test suite is not legacy in this sense.
> Ref: rules/09_legacy-refactoring.md, Key concepts (Legacy code = code without tests); Feathers, Working Effectively with Legacy Code, ch 1 (Changing Software)
> Similar: rules/09_legacy-refactoring.md, Self-check question 1

Q: In Feathers' legacy code change algorithm, which step is the riskiest, because code is changed before it has tests?
- Breaking dependencies, which should use only small, mechanical, preferably tool-assisted refactorings
- Identifying change points, which requires the agent to map every call site before anything is edited
- Writing tests, which requires the agent to guess the intended behaviour of code nobody understands
- Finding test points, which requires listing every effect the method has outside its return value
<!-- YW5zOjA= -->
> The algorithm is: identify change points, find test points, break dependencies, write tests, change and refactor. Breaking dependencies comes before the tests exist, so it must be done with small mechanical refactorings and close supervision. Identifying change points and test points is where an agent's code search helps most and carries little risk, since nothing is edited yet.
> Ref: rules/09_legacy-refactoring.md, Key concepts (The legacy code change algorithm); Feathers, Working Effectively with Legacy Code, ch 2 (Working with Feedback)
> Similar: rules/09_legacy-refactoring.md, Self-check question 2

## seams-tests

Q: What does a characterization test assert?
- The behaviour the code actually produces today, bugs included, recorded from a deliberately failing assertion
- The behaviour the specification requires, so that any deviation in the legacy code is exposed as a defect
- The sequence of calls the code makes to its collaborators, verified through mocks of every dependency
- The behaviour the agent predicts from reading the code, written down before the code is ever executed
<!-- YW5zOjA= -->
> A characterization test records what the code does, not what it should do: assert a value you know is wrong, read the failure, and write the actual value into the assertion. It pins behaviour so a refactor that changes it fails loudly. Testing against a spec is a different activity, and asserting on mocked call sequences is listed as a pitfall.
> Ref: rules/09_legacy-refactoring.md, Key concepts (Characterization tests) and Common pitfalls; Feathers, Working Effectively with Legacy Code, ch 13 (I Need to Make a Change, but I Don't Know What Tests to Write)
> Similar: rules/09_legacy-refactoring.md, Self-check question 4

Q: While characterizing a legacy invoice calculator, you find it applies a December discount before tax, which looks like a bug. What should you do?
- Fix the code at once and update the test, since a characterization test should never pin a known bug
- Delete that test case, because characterization suites must contain only behaviour the team agrees with
- Ask the agent to refactor and fix the bug in the same commit so reviewers see the whole change together
- Keep the test recording the current behaviour, and make any fix later as a separate, deliberate change
<!-- YW5zOjM= -->
> Characterization tests pin actual behaviour, bugs included: record it and keep it. Fixing it is a behaviour change and belongs in its own deliberate commit. Mixing a refactor with a behaviour change in one commit is a named pitfall, because reviewers can no longer tell which line changed what.
> Ref: rules/09_legacy-refactoring.md, Key concepts (Characterization tests) and Common pitfalls; deck class-09, "Characterization tests (Feathers ch 13)"

Q: In Feathers' seam model, what is the enabling point of an object seam created by passing an interface into a class's constructor?
- The interface declaration itself, because it defines which methods any substitute object must implement
- The constructor argument, because that is where the caller chooses whether the real or the fake object runs
- The method body that calls the interface, because that is the place where the behaviour actually changes
- The test assertion, because that is where the substituted behaviour is finally observed and checked
<!-- YW5zOjE= -->
> A seam is a place where behaviour can be altered without editing in that place; its enabling point is where you choose which behaviour runs. For a constructor-injected interface, the caller decides at the constructor argument whether the production or the fake implementation is used. The calling method body is the seam itself, not the enabling point.
> Ref: rules/09_legacy-refactoring.md, Key concepts (Seams); Feathers, Working Effectively with Legacy Code, ch 4 (The Seam Model)
> Similar: rules/09_legacy-refactoring.md, Self-check question 3

Q: A legacy method cannot run in a test harness because it contacts a licence server, and its only result is a row it writes to a database. Which reasons for breaking dependencies apply?
- Sensing for the licence server, since its reply must be observed; separation for the database row
- Separation for both, since each dependency is an external resource the harness has to replace
- Separation for the licence server, which blocks running; sensing for the row, which is unobservable
- Sensing for both, since a fake object only matters when it records what the code asked of it in the test
<!-- YW5zOjI= -->
> Separation means you cannot even run the code apart from its environment (a licence server, a socket, the clock); sensing means the code computes something you cannot observe (a database write, an email, a global). The licence server blocks running the method, and the written row is the effect you need to observe. A fake object usually solves both at once.
> Ref: rules/09_legacy-refactoring.md, Key concepts (Sensing and separation); Feathers, Working Effectively with Legacy Code, ch 3 (Sensing and Separation)

Q: You must add a validation step to an untested legacy method today, with no time to cover the method first. Which Feathers technique fits?
- Scratch refactoring, rewriting the method freely on a branch and merging the cleaner result afterwards
- A big-bang rewrite by the agent, replacing the method with a tested version generated from its behaviour
- Break Out Method Object, turning the whole method into a class whose locals become testable fields
- Sprout Method, writing the logic in a new tested method and calling it from one line in the old code
<!-- YW5zOjM= -->
> Sprout Method puts the new logic in a new, fully tested method and adds a single reviewable line to the legacy code; it is an ideal agent task. Scratch refactoring is a learning tool whose branch is thrown away, never merged, and a big-bang agent rewrite is fast to produce but impossible to verify.
> Ref: rules/09_legacy-refactoring.md, Key concepts (Understanding unknown code); deck class-09, "Adding behaviour without touching untested code (Feathers ch 6)"

## debugging

Q: In SWE-bench grading, which test set catches a patch that fixes the issue but breaks something else?
- `FAIL_TO_PASS`, the tests the real merged fix made pass, because they cover the whole affected module
- `PASS_TO_PASS`, the tests that passed before and must keep passing, because they detect regressions
- `FAIL_TO_PASS`, because any regression would show up first in the reproduction test for the issue
- Neither set, because SWE-bench grades only whether the agent's patch matches the merged one textually
<!-- YW5zOjE= -->
> A patch counts as solved if the fail-to-pass tests now pass and the pass-to-pass tests still pass. Fail-to-pass shows the issue is fixed; pass-to-pass shows nothing else broke. SWE-bench grades by running tests, not by comparing the patch to the merged fix.
> Ref: rules/09_legacy-refactoring.md, Key concepts (SWE-bench and its descendants); deck class-09, "SWE-bench-style issue fixing"
> Similar: rules/09_legacy-refactoring.md, Self-check question 5

Q: An agent's patch makes the failing reproduction test pass, but the agent cannot explain why the change works. What does the course conclude?
- The cause is still unknown; this is programming by coincidence and may special-case the test input
- It is acceptable, because a test that fails before and passes after is the full evidence a fix needs
- It should be merged and monitored, because production traffic will reveal whether the cause was found
- It shows that localization succeeded, because the edit landed in the file the merged fix also touched
<!-- YW5zOjA= -->
> The Pragmatic Programmer warns against programming by coincidence: a fix that makes the test pass without a reason has not found the cause. A failing-then-passing test is necessary but not sufficient, since a patch can special-case the test input; read it as you would a human's.
> Ref: rules/09_legacy-refactoring.md, Key concepts (Debugging with an agent); Hunt & Thomas, The Pragmatic Programmer (1st ed.), ch 6 §31 Programming by Coincidence

## migrations

Q: An agent has translated a legacy pricing module into another language, and the new code compiles. How should equivalence be validated?
- By reading both versions side by side, since a careful line-by-line review shows that the logic matches
- By trusting the compiler and type checker, since a clean build means the translated semantics are intact
- By differential tests that run old and new code on the same generated inputs and compare their outputs
- By asking a second agent to explain the new code, since a consistent explanation confirms the behaviour
<!-- YW5zOjI= -->
> Whole-project translation is still hard, so equivalence is checked by tests, not by reading: differential tests run old and new code on the same inputs, for example with property-based generators. Trusting a translation because it compiles is a named pitfall, and an agent's confident explanation must be verified against runs.
> Ref: rules/09_legacy-refactoring.md, Key concepts (Large migrations) and Code patterns; Ford, Richards, Sadalage & Dehghani, Software Architecture: The Hard Parts, ch 4 (Architectural Decomposition)
> Similar: rules/09_legacy-refactoring.md, Self-check question 8

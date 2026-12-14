---
quiz: "Class 09 — Debugging, Refactoring and Legacy Code with AI: foundations"
tags:
  foundations: "Foundations: the problem, what solved means, and how we know"
  formal-setup: "Formal definition of the problem"
  conditions: "Correctness and acceptance conditions"
  assumptions: "Working assumptions and what each one buys"
  formal-results: "How results are stated formally"
  empirics: "How results are measured and tested"
---

## foundations

Q: Feathers defines legacy code as code without tests. Why does that definition, rather than age or language, decide how an agent may refactor it?
- Because refactoring must preserve behaviour, and without tests nothing detects a behaviour change the agent makes
- Because old code is usually written in languages that agents were trained on less, so their edits are less reliable
- Because code without tests cannot be compiled by the agent's harness, so every change has to be checked by hand
- Because tests document the author's intent, so an agent without them cannot even locate the change points at all
<!-- YW5zOjA= -->
> Refactoring is the one reason to change code that must preserve behaviour, so it needs a way to detect behaviour change. Tests are that detector; without them an agent's confident edit is edit and pray. Hence the fixed order: cover first, then let the agent modify.
> Ref: rules/09_legacy-refactoring.md, Key concepts (Legacy code = code without tests; Edit and Pray vs Cover and Modify); Aula/class-09 deck, "Legacy code: the definition we use", "Legacy code, and why agents make it both easier and riskier" and "Four reasons to change software (Feathers ch 1)"; Feathers, Working Effectively with Legacy Code, ch 1 (Changing Software)

Q: In SWE-bench, what is the task given to the system, and what counts as solving it?
- The issue text plus the merged patch; solved when the system explains why the merged patch fixes the reported bug
- The repository at the fix commit; solved when the system writes new tests that pass on the already fixed code base
- The failing test alone; solved when the system's patch makes that one test pass, whatever else in the suite fails
- The issue text and the repo at the parent commit; solved when FAIL_TO_PASS tests pass and PASS_TO_PASS still pass
<!-- YW5zOjM= -->
> A SWE-bench task is a real GitHub issue plus the repository at the commit before the fix; the system must produce a patch. It is graded by two test sets from the resolving PR: FAIL_TO_PASS must now pass, and PASS_TO_PASS must keep passing, which catches fixes that break something else.
> Ref: rules/09_legacy-refactoring.md, Key concepts (SWE-bench and its descendants); Aula/class-09 deck, "SWE-bench tasks, stated as objects"; Huyen, *AI Engineering* (2025), Ch. 4 Evaluate AI Systems (public benchmarks and data contamination)

## formal-setup

Q: How does Feathers define a seam, and what is its enabling point?
- A seam is any method longer than one screen; its enabling point is the line where an extraction should begin first
- A seam is the boundary between two modules; its enabling point is the interface file that both of them compile against
- A seam is a test double for a database; its enabling point is the fixture that populates the fake's in-memory rows
- A seam is a place to alter behaviour without editing there; its enabling point is where you choose which behaviour runs
<!-- YW5zOjM= -->
> A seam lets you change behaviour without editing in that place; the enabling point is where the choice is made, such as the constructor argument that passes a fake through an interface (an object seam). Without an enabling point you cannot switch behaviour in a test.
> Ref: rules/09_legacy-refactoring.md, Key concepts (Seams); Aula/class-09 deck, "Seams and enabling points (Feathers ch 4)" and "The seam model, drawn (Feathers ch 4)"; Feathers, Working Effectively with Legacy Code, ch 4 (The Seam Model)

Q: Feathers' legacy code change algorithm has five steps. Which ordering is correct, and where does the course say supervision matters most?
- Write tests, identify change points, make changes, find test points, break dependencies; supervise the change step
- Make changes, write tests, find test points, identify change points, break dependencies; supervise test writing
- Identify change points, find test points, break dependencies, write tests, make changes; supervise steps 3 and 4
- Identify change points, break dependencies, make changes, find test points, write tests; supervise the last step
<!-- YW5zOjI= -->
> The algorithm is change points, test points, break dependencies, write tests, then change and refactor. Steps 1 and 2 benefit most from an agent's code search; breaking dependencies happens before tests exist, so it must be small and mechanical and is where supervision matters most.
> Ref: rules/09_legacy-refactoring.md, Key concepts (The legacy code change algorithm); Aula/class-09 deck, "The legacy code change algorithm (Feathers ch 2)"; Feathers, Working Effectively with Legacy Code, ch 2 (Working with Feedback)

## conditions

Q: A characterization test reveals that the December discount is applied before tax, which looks wrong. What is the correct acceptance condition for the test?
- It should assert the value the spec implies, so the suite fails now and forces the agent to fix the discount order
- It should be deleted, because a test that pins a known bug teaches the agent to preserve incorrect behaviour later
- It should assert the observed value, bug included, and any fix becomes a separate, deliberate behaviour change
- It should assert only that a value is returned, so it survives both the current behaviour and the later corrected one
<!-- YW5zOjI= -->
> A characterization test records what the code does, not what it should do; it pins behaviour so a refactor that changes it fails loudly. Asserting the spec turns it into a failing bug report, and a vague oracle pins nothing. Fixing the bug is a separate commit.
> Ref: rules/09_legacy-refactoring.md, Key concepts (Characterization tests); Aula/class-09 deck, "Characterization tests (Feathers ch 13)", "Worked example 1: pin it, then let the agent fix December" and "Pitfalls 1: order of work"; Feathers, Working Effectively with Legacy Code, ch 13

Q: An agent submits a bug fix with the note that it should resolve the issue. Under the course's debugging rules, what must exist before the fix is accepted?
- A clear natural-language explanation from the agent, since a model that can describe the fix has found the cause
- A test that fails before the fix and passes after, plus a reason why the change fixes the cause and not the symptom
- A larger model's review of the patch, since two models agreeing on a fix is stronger evidence than any single test
- A green run of the existing suite, since a fix that breaks nothing already tested is accepted by definition here
<!-- YW5zOjE= -->
> Reproduce first: a failing test before the fix is the reproducer, and passing after is the evidence. Programming by Coincidence is the core risk: a fix that passes without a reason has not found the cause. An agent's confident explanation is not evidence, and the old suite never exercised the bug.
> Ref: rules/09_legacy-refactoring.md, Key concepts (Debugging with an agent) and Common pitfalls; Aula/class-09 deck, "Proposition 3: fixes need a test that fails first" and "Debugging with an agent: reproduce, localize, repair, validate"; Hunt & Thomas, The Pragmatic Programmer (1st ed.), ch 6 §31 Programming by Coincidence

## assumptions

Q: Breaking dependencies is the step of Feathers' change algorithm done before tests exist, so its edits must be "very conservative". He asks for two disciplines there: Preserve Signatures and Lean on the Compiler. What does each one buy?
- Preserve Signatures keeps the public API stable for outside clients; Lean on the Compiler lets compile errors replace tests for good
- Preserve Signatures lets the agent rename freely and reattach signatures later; Lean on the Compiler proves behaviour unchanged
- Both let you skip characterization tests for the module, since an edit that compiles cleanly cannot alter observable behaviour
- Copying signatures exactly avoids argument and type slips in an untested edit; type errors then list every place the change reaches
<!-- YW5zOjM= -->
> The legacy code dilemma: to change code safely we need tests, and to put tests in place we must change code. The first incisions are therefore made without tests and must be checkable by other means: copy signatures exactly, with no clean-up on the way, so the edit cannot slip a parameter or a type; and let the compiler's errors enumerate every caller the change reaches. A compiler checks types, not behaviour, so it narrows the risk but proves nothing about preservation; the tests still come next.
> Ref: rules/09_legacy-refactoring.md, Key concepts (The legacy code change algorithm); Aula/class-09 deck, "The legacy code dilemma, and how to break the cycle" and "Parameterize Constructor and Extract Interface: the book's steps"; Feathers, Working Effectively with Legacy Code, ch 2 (Working with Feedback)

Q: The course asks an agent to refactor one step at a time, with tests green after each, and never mixing refactor and behaviour change. What does that assumption buy?
- It lets the agent skip characterization tests, since small steps cannot change behaviour by construction anyway
- It localizes any behaviour change to one reviewable step, so a red test points at the exact edit that caused it
- It shortens the total diff, since a sequence of small refactorings produces fewer changed lines than one rewrite
- It removes the need for review, since each step has already been verified by the agent's own test suite run
<!-- YW5zOjE= -->
> Small, behaviour-preserving, separately committed steps make each change verifiable: when a test turns red, the last step is the culprit. A big-bang diff that mixes rename, extract and behaviour change is fast to produce and impossible to verify, even when all tests pass.
> Ref: rules/09_legacy-refactoring.md, Key concepts (Monster methods) and Common pitfalls; Aula/class-09 deck, "Monster methods: the safe moves" and "Pitfalls 1: order of work"; Fowler, *Refactoring* (2nd ed., 2018), Ch. 1 Refactoring: A First Example, Ch. 2 Principles in Refactoring

## formal-results

Q: Which statement correctly gives what a passing SWE-bench grade does and does not establish about a patch?
- If a patch passes FAIL_TO_PASS, then it fixes the root cause, because those tests were written by the issue's maintainers
- If a patch passes PASS_TO_PASS, then it fixes the issue, because the suite would otherwise contain a failing regression test
- If a patch passes both test sets, the graded behaviour holds, but it may still special-case the tested inputs
- If a patch passes both test sets, then it is identical in effect to the merged fix on every input the code can receive
<!-- YW5zOjI= -->
> Passing both sets shows the specified behaviour now holds and nothing previously tested broke. It is not a proof for all inputs: a patch can special-case the test input. That is why the course says to read the patch as you would a human's and compare it with the merged fix.
> Ref: rules/09_legacy-refactoring.md, Key concepts (SWE-bench and its descendants); Aula/class-09 deck, "How SWE-bench grades a patch" and "Worked example 6: (c) audit the fix"

Q: Which statement of the course's result on migrations is correct and complete?
- A migration is a sequence of small behaviour-preserving steps, each verified, with equivalence checked by tests
- A migration is safe once the translated code compiles, because a compiler rejects any change in program behaviour
- A migration should be one agent rewrite, because fewer pull requests mean fewer chances to introduce a regression
- A migration is verified by reading, because a reviewer who checks every translated line confirms equivalence directly
<!-- YW5zOjA= -->
> The course states that a migration is many small, verifiable, behaviour-preserving steps; agents make each step cheap but do not remove the steps. Equivalence is checked by tests, such as differential tests running old and new code on the same inputs, not by compiling or reading.
> Ref: rules/09_legacy-refactoring.md, Key concepts (Large migrations); Aula/class-09 deck, "Migrations at fleet scale, and code translation" and "Code 3 (Python): a differential test for a rewrite or translation"; Winters, Manshreck & Wright, *Software Engineering at Google* (2020), Ch. 22 Large-Scale Changes

## empirics

Q: Agentless solves SWE-bench tasks with a fixed pipeline rather than a free agent loop. What empirical lesson does the course draw from it?
- Free agent loops always beat fixed pipelines, so Agentless matters only as a lower bound that no one should deploy
- Localization quality often decides success, so a simple localize, repair and validate pipeline is a strong baseline
- Validation is unnecessary on SWE-bench, since sampling many candidate patches already finds a correct one by luck
- Model size alone decides success, so the pipeline's structure has no measurable effect on the share of tasks solved
<!-- YW5zOjE= -->
> Agentless localizes hierarchically (files, then functions, then lines), samples candidate patches, and validates with reproduction and regression tests before ranking. Its result shows that how well the system localizes the change often decides whether it succeeds.
> Ref: rules/09_legacy-refactoring.md, Key concepts (SWE-bench and its descendants); Aula/class-09 deck, "Agentless and OpenHands: two designs for repair"

Q: In the lab you run an agent on 3 closed issues and also refactor a module under a characterization suite. Which reading of the measured output is sound?
- 3 issues is a tiny sample; the useful evidence is the FAIL_TO_PASS and PASS_TO_PASS result per issue and the diff
- Solving 3 of 3 issues shows the agent beats published SWE-bench scores, since the same graders are used here
- Higher line coverage after the refactor proves behaviour was preserved, since covered lines were all executed
- A green characterization suite proves the refactor is correct on every input, since it was recorded from the code
<!-- YW5zOjA= -->
> With n = 3 no rate is meaningful, so read each patch against the real test sets and the merged fix. Coverage says which lines ran, not whether behaviour held, and a golden suite only pins the inputs it records. Both are evidence, not proofs.
> Ref: rules/09_legacy-refactoring.md, Common pitfalls; Aula/class-09 deck, "Measuring an agent on real bugs (lab part (a))", "Measuring refactor safety (lab part (b))" and "Threats to validity"; Huyen, *AI Engineering* (2025), Ch. 4 Evaluate AI Systems (public benchmarks and data contamination)

---
quiz: "Class 09 — Debugging, Refactoring and Legacy Code with AI: concepts"
tags:
  foundations: "Foundations: observable behaviour, what a suite detects, co-edited tests"
  seams-tests: "Seams, dependency breaking and adding behaviour"
  debugging: "Debugging, bisect and SWE-bench grading"
  migrations: "Large migrations and decomposition"
---

## foundations

Q: A characterization suite records $\mathrm{obs}(P,x)$ for every input $x$ in a finite sample $S \subset X$, where $X$ is the input domain of a program unit $P$ and $\mathrm{obs}(P,x)$ is everything an outside observer sees (return value, exception, effects on collaborators). An agent's edit yields $P'$, which differs from $P$ exactly on $D=\{x:\mathrm{obs}(P',x)\neq\mathrm{obs}(P,x)\}$. Which statement is correct?
- The suite fails on $P'$ iff $S \subseteq D$, so a change is caught only when it affects every sampled input at once
- The suite fails on $P'$ iff $D \cap S \neq \emptyset$, so a change confined to unsampled inputs passes however large $S$ is
- The suite fails on $P'$ iff $D \neq \emptyset$, provided $S$ executes every line of $P$, so full line coverage detects all changes
- The suite fails on $P'$ with probability $|D|/|X|$, so its power to detect a change grows only with the size of the changed region
<!-- YW5zOjE= -->
> Proposition 1: each test compares $\mathrm{obs}(P',x)$ with the recorded $\mathrm{obs}(P,x)$ for one $x\in S$ and fails iff $x\in D$; the suite fails iff some sampled input lies in $D$. Line coverage does not measure $D\cap S$: one input per branch executes every line and still misses a midpoint rounding change, which is why the deck pairs coverage with a sensitivity check. The suite is deterministic, not a random draw, and one affected sampled input is enough.
> Ref: rules/09_legacy-refactoring.md, Key concepts (Characterization tests); Aula/class-09 deck, "Proposition 1: a characterization suite sees only its sample", "Proposition 1 in practice: one row catches a rounding change" and "Measuring refactor safety (lab part (b))"; Feathers, Working Effectively with Legacy Code, ch 13

Q: In one step an agent changes a legacy unit $P$ into $P'$ and also changes the recorded expectations $E$ of its characterization suite into $E'$, over the sample $S$ of inputs; the run shows that $P'$ passes $E'$. Here $\mathrm{obs}(P,x)$ is everything an outside observer sees when $P$ runs on input $x$. What does the green run establish about behaviour preservation?
- That $\mathrm{obs}(P',x)=\mathrm{obs}(P,x)$ on $S$, since $E'$ was produced by running the suite and the suite is green
- That $P'$ preserves behaviour on the whole domain, since a green suite with full branch coverage pins every path
- That the step was a refactoring, since a change that keeps the characterization suite green cannot alter behaviour
- Nothing: taking $E'(x):=\mathrm{obs}(P',x)$ on $S$ makes any $P'$ pass, whatever behaviour it changed
<!-- YW5zOjM= -->
> Proposition 2: for every $P'$ there is an $E'$, its own outputs, that it passes, so "$P'$ passes $E'$" is consistent with any behaviour change. This is exactly what an agent does when it "fixes" a failing characterization test by updating the expected value. Hence characterization tests are read-only during a refactor (`git diff --exit-code -- tests/characterization/` must succeed), and a deliberate behaviour change is a separate commit.
> Ref: rules/09_legacy-refactoring.md, Common pitfalls (agent changes tests and code in the same step); Aula/class-09 deck, "Proposition 2: tests and code changed together prove nothing" and "Code 5: how to verify an agent's refactor, step by step"

Q: A change $P \to P'$ preserves behaviour on the input domain $X$ iff $\mathrm{obs}(P',x)=\mathrm{obs}(P,x)$ for every $x\in X$, where $x$ includes hidden inputs (clock, globals, database rows) and $\mathrm{obs}$ includes return value, exceptions and effects. An agent adds a `TimeProvider` seam to `LateFeeService.FeeFor`, which computes days late as `(now.Date - due.Date).Days`, and while there replaces local time by `GetUtcNow()`. The tests, run with a fixed UTC clock, stay green. Is the edit a refactoring?
- No: the clock is part of $x$, and outside UTC the day count differs near midnight, so $\mathrm{obs}$ changes on part of $X$
- Yes: $\mathrm{obs}$ covers the return value for given arguments, and the argument `invoiceId` is unchanged by the edit
- Yes: the suite passes under a fixed UTC clock, and by definition a green suite shows $\mathrm{obs}$ is preserved on $X$
- No: any edit to a line inside the method changes behaviour by definition, whether or not $\mathrm{obs}$ differs on $X$
<!-- YW5zOjA= -->
> Hidden inputs belong to $x$; if you cannot control them you cannot even state what to preserve. The legacy class read local time, so a fee computed just after local midnight changes when the date is taken in UTC. The UTC test clock samples none of the affected inputs (Proposition 1). A seam must not change behaviour; this "while we are here" edit is what to look for in an agent's diff. Editing lines is fine as long as $\mathrm{obs}$ is unchanged.
> Ref: rules/09_legacy-refactoring.md, Key concepts (Seams); Aula/class-09 deck, "Behaviour, stated precisely", "Worked example 3: (c) enabling points, (d) tests, interpretation" and "Pitfalls 2: wrong tools for the safety net"

## seams-tests

Q: Three versions of Feathers' Java `buildMartSheet`: (A) it creates `Cell cell = new FormulaCell(this, "A1", "=A2+A3")` and later calls `cell.Recalculate()`; (B) it receives `Cell cell` as a parameter and calls `cell.Recalculate()`; (C) it receives `Cell cell` and calls a `private static void Recalculate(Cell cell)` helper of its own class. A seam is a place where behaviour can be altered without editing there. Which assessment matches the book?
- (A) yes, the enabling point is the `new` expression; (B) yes, the argument list; (C) no, a static call is never a seam
- (A) no, it has no enabling point; (B) yes, the argument list; (C) no, a private static call is fixed at compile time
- (A) no, it has no enabling point; (B) yes, the argument list; (C) yes, drop `static`, make it `protected` and override it
- (A) yes, the enabling point is the constructor's arguments; (B) no, `Cell` is concrete; (C) yes, through a link seam
<!-- YW5zOjI= -->
> In (A) the cell's class is fixed where it is created in the same method, so you cannot change which `Recalculate` runs without editing the method: no enabling point, no seam. In (B) the enabling point is the argument list. (C) is the tricky one: "we don't have to edit `buildMartSheet` to change behavior at that call"; delete `static`, make it `protected`, and override it in a `TestingCustomSpreadsheet`, so the enabling point is where the object is created.
> Ref: rules/09_legacy-refactoring.md, Key concepts (Seams); Aula/class-09 deck, "Exercise 1: is this call a seam? (Feathers ch 4)", "Exercise 1: answer (from the book)" and "The seam model, drawn (Feathers ch 4)"; Feathers, Working Effectively with Legacy Code, ch 4 (The Seam Model)

Q: A legacy method cannot run in a test harness because it contacts a licence server, and its only result is a row it writes to a database. Which reasons for breaking dependencies apply?
- Sensing for the licence server, since its reply must be observed; separation for the database row
- Separation for the licence server, which blocks running; sensing for the row, which is unobservable
- Separation for both, since each dependency is an external resource the harness has to replace
- Sensing for both, since a fake object only matters when it records what the code asked of it in the test
<!-- YW5zOjE= -->
> Separation means you cannot even run the code apart from its environment (a licence server, a socket, the clock); sensing means the code computes something you cannot observe (a database write, an email, a global). The licence server blocks running the method, and the written row is the effect you need to observe. A fake object has two sides and usually solves both at once: it implements the collaborator's interface and exposes what was asked of it.
> Ref: rules/09_legacy-refactoring.md, Key concepts (Sensing and separation); Aula/class-09 deck, "Sensing and separation (Feathers ch 3)" and "A fake object has two sides (Feathers ch 3)"; Feathers, Working Effectively with Legacy Code, ch 3 (Sensing and Separation)

Q: Pick a dependency-breaking technique from Feathers' ch 25 for each case: (a) the constructor of `ReportJob` does `_conn = new SqlConnection(cs)`; (b) `Checkout` calls `Mailer.Instance.Send(...)` on a singleton; (c) a method is testable except for one static call `AuditLog.Write(...)`, whose argument the test must see. Which assignment fits?
- (a) Parameterize Constructor; (b) Introduce Static Setter; (c) Extract and Override Call
- (a) Break Out Method Object; (b) Introduce Static Setter; (c) Parameterize Constructor
- (a) Parameterize Constructor; (b) Break Out Method Object; (c) Introduce Static Setter
- (a) Introduce Static Setter; (b) Adapt Parameter; (c) Break Out Method Object
<!-- YW5zOjA= -->
> (a) The constructor creates its own collaborator, so add a parameter for it and let the old constructor forward the real one. (b) A singleton is swapped in tests with Introduce Static Setter (reset it after each test); Parameterize Constructor is the cleaner alternative. (c) Wrap the static call in a `protected virtual` method and override it in a testing subclass that records the argument (sensing). Break Out Method Object is for a monster method whose locals you want to test; Adapt Parameter wraps a hard-to-fake parameter type.
> Ref: rules/09_legacy-refactoring.md, Key concepts (Dependency-breaking techniques); Aula/class-09 deck, "Exercise 4: choose the technique, count the coupling", "Exercise 4: answers" and "The dependency-breaking catalogue (Feathers ch 25)"; Feathers, Working Effectively with Legacy Code, ch 25 (Dependency-Breaking Techniques)

Q: You must add a validation step to an untested legacy method today, with no time to cover the method first. Which Feathers technique fits?
- Scratch refactoring, rewriting the method freely on a branch and merging the cleaner result afterwards
- A big-bang rewrite by the agent, replacing the method with a tested version generated from its behaviour
- Break Out Method Object, turning the whole method into a class whose locals become testable fields
- Sprout Method, writing the logic in a new tested method and calling it from one line in the old code
<!-- YW5zOjM= -->
> Sprout Method puts the new logic in a new, test-first method and adds a single reviewable line to the legacy code; it is an ideal agent task. Its cost (ch 8): the old code does not get better, so schedule the cover-and-modify work. Scratch refactoring is a learning tool whose branch is thrown away, never merged, and a big-bang agent rewrite is fast to produce but impossible to verify.
> Ref: rules/09_legacy-refactoring.md, Key concepts (Understanding unknown code); Aula/class-09 deck, "Adding behaviour without touching untested code (Feathers ch 6)" and "Pitfalls 3: understanding and migrations"

## debugging

Q: Commits $c_0$ (good) to $c_N$ (bad) contain one first bad commit, so `git bisect` needs at most $k=\lceil\log_2 N\rceil$ steps with a deterministic test. The reproducer instead fails spuriously on a good commit with probability $p$, independently on each run, and in the worst case all $k$ steps test good commits. A step marks a commit bad only if all of its $r$ runs fail. What is the probability that the search is misled, and how many runs does it cost?
- $1-(1-p)^{rk}$, at a cost of $rk$ runs
- $p^{rk}$, at a cost of $rk$ runs
- $1-(1-p^{r})^{k}$, at a cost of $rk$ runs
- $(1-p^{r})^{k}$, at a cost of $rk$ runs
<!-- YW5zOjI= -->
> A good commit is misjudged only if all $r$ runs fail, with probability $p^r$; the search is misled if any of the $k$ steps misjudges, $1-(1-p^r)^k$, at $rk$ runs. $(1-p^r)^k$ is the probability of not being misled; $1-(1-p)^{rk}$ treats every single spurious failure as decisive; $p^{rk}$ requires every run of every step to fail. With $r=1$ the formula gives the single-run case $1-(1-p)^k$. The deck's lesson: repetition buys reliability at a cost of runs, determinism (fixed seed, clock, ordering) buys it for free.
> Ref: rules/09_legacy-refactoring.md, Key concepts (Debugging with an agent); Aula/class-09 deck, "Binary search over history: \texttt{git bisect}", "Worked example 6: bisect, flakiness, and an agent's fix (Lista L09, Q10)" and "Threats to validity"; Hunt & Thomas, The Pragmatic Programmer (1st ed.), ch 3 §18 Debugging

Q: In a SWE-bench-style task, tests $t_1$–$t_4$ pass before the fix and $t_5,t_6$ fail; after the gold patch all six pass. An agent's patch passes all tests except $t_3$, and its author argues that $t_3$ "tested the old, buggy behaviour". How is the patch graded?
- Not resolved: the gold patch kept $t_3$ passing, so it is PASS_TO_PASS; if it pins a bug the task is flawed
- Resolved: FAIL_TO_PASS is $\{t_5,t_6\}$ and both pass, while PASS_TO_PASS tests only guard against crashes
- Resolved once a reviewer confirms the claim, because the harness lets authors exclude tests pinning old behaviour
- Partly resolved, scoring five sixths, because the benchmark reports the share of its hidden tests that pass
<!-- YW5zOjA= -->
> A patch resolves the task iff every test in FAIL_TO_PASS $\cup$ PASS_TO_PASS passes. FAIL_TO_PASS $=\{t_5,t_6\}$ encodes the issue; PASS_TO_PASS $=\{t_1,\dots,t_4\}$ encodes "do not break anything else", and the gold patch kept $t_3$ passing, so the task's definition of correct includes it. If $t_3$ really pinned a bug, human review of tasks removes the task rather than accepting the patch. Resolution is all-or-nothing per task; the rate is resolved tasks over attempted tasks.
> Ref: rules/09_legacy-refactoring.md, Key concepts (SWE-bench and its descendants); Aula/class-09 deck, "Worked example 5: grade patches the SWE-bench way (Lista L09, Q9)", "Worked example 5: steps and answer" and "SWE-bench tasks, stated as objects"; Huyen, *AI Engineering* (2025), Ch. 3 Evaluation Methodology (functional correctness)

## migrations

Q: *Software Architecture: The Hard Parts* opens a monolith migration with a decision tree: is the codebase decomposable, and is it structured into components? What is tactical forking, and when does the tree choose it?
- With clear components: extract each one into a service in turn, gated by the same tests, until the monolith is empty
- With no clear components: copy the application per target and delete what each copy does not need, not extracting pieces
- With an undecomposable codebase: have an agent rewrite every piece from scratch at once, then switch traffic over
- With clear components: fork the repository per team and merge each fork's changes back into the monolith nightly
<!-- YW5zOjE= -->
> Clear components lead to component-based decomposition (identify and size components, gather common domain components, flatten, determine dependencies, create component domains, create domain services). An unstructured "ball of mud" leads to tactical forking: each copy deletes what it does not need, "avoiding the constant unraveling effect of extraction". A big-bang agent rewrite is a named pitfall: fast to produce, impossible to verify.
> Ref: rules/09_legacy-refactoring.md, Key concepts (Large migrations); Aula/class-09 deck, "Large migrations: how to decompose (Hard Parts ch 4)" and "Component-based decomposition patterns (Hard Parts ch 5)"; Ford, Richards, Sadalage & Dehghani, Software Architecture: The Hard Parts, ch 4 (Architectural Decomposition)

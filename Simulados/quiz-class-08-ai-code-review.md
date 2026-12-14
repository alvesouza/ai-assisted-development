---
quiz: "Class 08 — AI Code Review and Design Quality: concepts"
tags:
  foundations: "Foundations: ranked findings, evidence locality and the main sequence"
  review-pipeline: "Findings, layers and risk-based review"
  design-quality: "Design quality and slop"
---

## foundations

Q: A reviewer's findings $f_1,\dots,f_n$ are sorted by confidence; $t_j=1$ if $f_j$ matches one of the known defects $D$ (each defect matched at most once), else 0. With $R@k=\frac{1}{|D|}\sum_{j\le k}t_j$ and $P@k=\frac1k\sum_{j\le k}t_j$, which statement is correct?
- Both $R@k$ and $P@k$ fall as $k$ grows, so the reviewer should cut its own list short before anyone reads it
- $R@k$ never falls as $k$ grows while $P@k$ can move either way, so the reader can choose $k$ afterwards
- $P@k$ never falls as $k$ grows while $R@k$ can move either way, so a longer list is always the more precise
- Both $R@k$ and $P@k$ rise with $k$, so a reviewer that reports more findings is better on both measures
<!-- YW5zOjE= -->
> Proposition 2: $R@(k+1)-R@k=t_{k+1}/|D|\ge0$, while $P@(k+1)-P@k=(k\,t_{k+1}-\sum_{j\le k}t_j)/(k(k+1))$ changes sign with each label. Reading further down a ranked list never loses recall, so nothing is lost by reporting everything and the reader picks $k$ as an attention budget. In list L08 the top 6 of the unfiltered run beat the "high severity only" run on both precision and recall.
> Ref: rules/08_ai-code-review.md, Key concepts (Recall vs precision for reviewers); Aula/class-08 deck, "Proposition 2: ranked output, recall and precision at $k$" and "The precision and recall curve of run A (Lista L08, Q8)"; Huyen, *AI Engineering* (2025), Ch. 3 Evaluation Methodology (AI as a judge)

Q: A defect $d$ is witnessed by a set $W_d$ of lines that, read together, show its failure scenario; a reviewer reads a context $\mathcal{C}$ before commenting. A change makes `find_user` return `None`, and an unchanged caller dereferences the result. What does the course conclude for a diff-only reviewer that verifies before reporting?
- It flags the defect anyway, since the part of $W_d$ in the diff is enough to name the failing input and outcome
- It flags the defect at low severity, since disciplined reviewers report every guess about $W_d$ but rank it last
- It flags the defect only if the tests fail, since the caller in $W_d$ is exercised by the existing test suite
- It drops the defect: with $W_d\not\subseteq\mathcal{C}$ any finding is conditional, so its recall on $d$ is zero
<!-- YW5zOjM= -->
> Proposition 1: a concrete scenario needs every line on the failing path. The changed return type is in the diff, the dereference is in unchanged code, so the reviewer can only write "if the caller…", and rule #2 (verify before reporting) removes such conditional findings. Recall on a defect class is bounded by how often its witnesses fit in the context: give the reviewer callers, tests and intent, or route the class elsewhere. Unchanged tests often cover only the happy path.
> Ref: rules/08_ai-code-review.md, Key concepts (Layered review and risk-based oversight) and Self-check question 6; Aula/class-08 deck, "Proposition 1: a reviewer cannot flag what it cannot see" and "Where the witnesses live"

Q: A module has abstractness $A\in[0,1]$ and instability $I\in[0,1]$, and its distance from the main sequence is $D=|A+I-1|$. Which statement is correct?
- $D\in[0,1]$, $D$ is $\sqrt2$ times the distance from $(I,A)$ to the line $A+I=1$, and $D=1$ only at $(0,0)$ and $(1,1)$
- $D\in[0,2]$, $D$ is exactly the Euclidean distance from $(I,A)$ to the line $A+I=1$, and $D=2$ is reached only at the point $(1,1)$
- $D\in[0,1]$, $D$ is the Euclidean distance from $(I,A)$ to the origin $(0,0)$, and $D=1$ holds only on the main sequence itself
- $D\in[-1,1]$, its sign tells the zone of pain from the zone of uselessness, and $D=0$ holds only at the single point $(0.5,0.5)$
<!-- YW5zOjA= -->
> Proposition 4: $A+I\in[0,2]$ gives $|A+I-1|\in[0,1]$; the point-to-line distance is $|I+A-1|/\sqrt2$, so $D$ is a normalised distance, zero on the whole main sequence. $D=1$ at $(0,0)$ is the zone of pain (concrete and depended on, like the `Shared` module of list L08 that fails a $D>0.5$ fitness function) and at $(1,1)$ the zone of uselessness. The absolute value removes the sign.
> Ref: rules/08_ai-code-review.md, Key concepts (Design quality vocabulary: Modularity metrics); Aula/class-08 deck, "Proposition 4: $D$ is a normalised distance" and "The main sequence, with the five modules of Lista L08 Q7"; Richards & Ford, *Fundamentals of Software Architecture* ch 3 Modularity

## review-pipeline

Q: An agent's `cancel_order(db, user, order_id)` passes its happy-path test. Review finds: F1, the SQL is built by interpolating `order_id`; F2, `user` is never used, so anyone can cancel any order; F3, a cancelled order can be cancelled and refunded again; F4, the refund is sent before the status change is committed. Which finding should never have reached a human or AI reviewer?
- F2, since a missing ownership check is a known pattern that a type checker flags on every pull request
- F4, since a static analyser can prove the order of refund and commit without knowing the deployment
- F1, since a SAST rule such as Bandit's B608 flags string-built SQL on every pull request, in Layer 1
- F3, since a linter rule on status values decides it, leaving people the injection and ownership checks
<!-- YW5zOjI= -->
> Layer 1 takes what a tool decides with certainty: Semgrep or Bandit (B608) flag f-string SQL on every PR. F2 needs the intent "only the owner may cancel", F3 the state machine, and F4 reasoning about failure and concurrency; no linter has those, so model and human attention belong there. "Never spend model tokens on what a linter decides."
> Ref: rules/08_ai-code-review.md, Key concepts (Layered review and risk-based oversight); Aula/class-08 deck, "Worked example 2: findings F4--F5 and the right layer" and "Layer 1: the deterministic gate"; Winters, Manshreck & Wright, *Software Engineering at Google* (2020), Ch. 20 Static Analysis

Q: A pull request changes the authentication middleware and adds a database migration; CI and the AI reviewer are both green. Under risk-based human oversight, how should it be routed?
- High tier: a specialist human reviewer plus a threat model, because auth and migrations are high-risk signals
- Low tier: auto-merge is allowed, because green CI and a clean AI review already cover the risky paths
- Medium tier: one generalist human skims it, because the AI pass has already screened the security issues
- No human tier at all: a second AI reviewer with a security prompt replaces the person for this change
<!-- YW5zOjA= -->
> Routing depends on what the change touches, not on whether the automated layers are green. Auth, payments, migrations, concurrency, crypto and public APIs are high-risk signals that get a specialist human and a threat model; encode the routing in CODEOWNERS and branch protection. Treating a green AI review as approval is automation bias: the AI reviewer is a second opinion, not an owner.
> Ref: rules/08_ai-code-review.md, Key concepts (Layered review and risk-based oversight) and Common pitfalls; Aula/class-08 deck, "Layer 3: risk-based human oversight" and "Pitfalls 1: trusting the gate"
> Similar: rules/08_ai-code-review.md, Self-check question 8

Q: A finding says: the refund is sent before the status change is committed and the read–check–write is not atomic, so a failed commit or two concurrent calls refund twice. The diff does not show how many workers serve the endpoint. How should it be reported under the finding contract?
- Drop it, since a finding whose confidence is not high cannot be refuted and so only costs the author time
- Report it at medium severity, since severity and confidence form one score and the doubt lowers both
- Hold it until load tests have run, since nothing about concurrency may be reported without observed output
- Report it as severity high, confidence medium, labelled, since impact and likelihood are separate axes
<!-- YW5zOjM= -->
> A finding is $(\ell,c,s,\sigma,\kappa)$: severity is the impact if real, confidence the probability it is real. This one has a concrete, refutable scenario, so it meets rule #1; its confidence is medium only because the deployment's concurrency lies outside the diff (Proposition 1). A high-severity, low- or medium-confidence finding is reported and labelled, and ranking, not suppression, handles the doubt. Rule #5 forbids claiming tests pass without output; it does not forbid reporting risks.
> Ref: rules/08_ai-code-review.md, Key concepts (The finding contract); Aula/class-08 deck, "Severity and confidence are two axes" and "Worked example 2: findings F4--F5 and the right layer"

## design-quality

Q: A controller reads `order.Customer.Address.City`. What does the Law of Demeter say about this line?
- It is acceptable, because each property access is a plain getter and getters never create any coupling
- It couples the controller to the structure of several types; ask Order itself for the shipping city instead
- It violates DRY rather than Demeter, since the same chain probably appears in other controllers as well
- It is a performance smell, because each hop in the chain costs an extra database query at run time
<!-- YW5zOjE= -->
> The Law of Demeter says to call only your own methods, your parameters', objects you created and your direct components. A navigation chain ties the caller to the internal structure of every type along it, so any change to that structure ripples outward. The fix is to ask the object that owns the knowledge, e.g. an Order.ShippingCity() method; the cost the book names is forwarding methods.
> Ref: rules/08_ai-code-review.md, Key concepts (Design quality vocabulary) and Code patterns; Aula/class-08 deck, "Design vocabulary 3: the Law of Demeter for functions" and "Worked example 6: steps and answer"; Hunt & Thomas, The Pragmatic Programmer (1st ed.), ch 5 §26 Decoupling and the Law of Demeter

Q: A team wants to guarantee that the domain layer never depends on the infrastructure layer while agents keep generating code. Which approach does the course favour?
- Add the layering rule to the AI reviewer's prompt so it comments whenever a new import crosses the boundary
- Assign a human architect to read every pull request and reject any change that adds a cross-layer reference
- Write a fitness function: an architecture test run in CI that fails the build on that dependency
- Document the layering rule in the README so both agents and new team members read it before changing code
<!-- YW5zOjI= -->
> A fitness function is an automated check that an architectural property still holds, run in CI. A rule enforced by a failing build beats a rule in a prompt: the AI reviewer may miss or skip it, while the build cannot. Verify it by planting a violation and watching it fail. Human review of every PR does not scale to high-volume generation.
> Ref: rules/08_ai-code-review.md, Key concepts (Design quality vocabulary); Aula/class-08 deck, "Fitness functions and slop" and "Code 3 (Python): a layering rule as a failing build"; Richards & Ford, Fundamentals of Software Architecture, ch 6 (Measuring and Governing Architecture Characteristics)

Q: Which feature of a generated diff marks it as slop rather than merely an unfamiliar but valid style?
- A defensive branch for an impossible state, such as checking whether a parser that never returns None did so
- Early returns used where the team usually nests conditions, although both forms express the same logic
- A list comprehension written where nearby code uses explicit loops, with identical behaviour in both cases
- A standard-library function used where colleagues usually write a short helper that does the same thing
<!-- YW5zOjA= -->
> Slop is generated code that compiles and passes shallow tests but adds needless surface: speculative abstractions, defensive branches for impossible states, duplicated helpers, narrating comments, dead flexibility. The other options are differences of style with identical behaviour and no added surface. The review question for slop is "what would I delete?".
> Ref: rules/08_ai-code-review.md, Key concepts (Slop); Aula/class-08 deck, "Typical smells of AI-generated diffs"
> Similar: rules/08_ai-code-review.md, Self-check question 7

Q: Asked to apply a percentage discount, an agent adds an `IDiscountCalculator` interface with one implementation and a factory, narrating comments, a `pct == null` check on a `decimal`, and a `catch (Exception)` that prints the message and returns `price`. The repo already has `Money.ApplyPercent`. Which part changes behaviour, not just surface?
- The interface and its factory, since an extra level of indirection changes which method the runtime calls
- The `pct == null` check, since it throws on a zero discount and so rejects inputs the helper would accept
- The narrating comments, since generated comments drift from the code and mislead the next change made
- The catch-all, since on an overflow it returns the undiscounted price where the helper raises an exception
<!-- YW5zOjM= -->
> The interface and factory are speculative generality, the comments narrate, and `pct == null` on a value type is always false (the compiler warns CS0472): all surface, no behaviour. The catch-all is worse than slop: in the list's run `Apply(decimal.MaxValue, -50m)` printed the message and returned the undiscounted price while `Money.ApplyPercent` raised `OverflowException`. The fix deletes all of it, validates the percentage at the boundary and calls the existing helper (one rule, one place: DRY).
> Ref: rules/08_ai-code-review.md, Key concepts (Slop; Design quality vocabulary); Aula/class-08 deck, "Worked example 5: steps" and "Worked example 5: answer"

---
quiz: "Class 08 — AI Code Review and Design Quality: concepts"
tags:
  review-scope: "What AI review catches and misses"
  review-findings: "Findings, precision and recall"
  review-pipeline: "Layered, risk-based review"
  design-quality: "Design quality and slop"
---

## review-scope

Q: Which defect in an agent's pull request is an AI reviewer most likely to miss?
- String-built SQL passed to a query call, which is a known insecure pattern visible in the changed lines
- A new date parser added beside an equivalent helper that already exists in another file of the repo
- An off-by-one loop bound in the changed function, which shows up directly in the lines of the diff
- A variable assigned in the new code and never read again, leaving a dead branch in the same function
<!-- YW5zOjE= -->
> The further a defect's evidence lies from the diff, the less an AI reviewer sees it. A duplicated helper is only visible if the reviewer searches the rest of the repository, which is the "Beyond the Diff" argument. Injection patterns, off-by-one bounds and unused variables are local and visible in the changed lines, which is exactly where AI review is strong.
> Ref: rules/08_ai-code-review.md, Learning goals and Key concepts (Layered review); deck class-08, "What AI review catches and what it misses"
> Similar: rules/08_ai-code-review.md, Self-check question 6

Q: An agent's pull request passes every test, and the same agent wrote both the code and the tests. What should the reviewer check first?
- The coverage report, since a high line-coverage figure shows the new tests exercise the changed code well
- The AI reviewer's summary, since a clean automated pass confirms the agent's own tests can be trusted
- The production diff line by line, since tests only matter once the implementation itself is understood
- The test diff: whether each new test fails on the parent commit and whether any assertion was loosened
<!-- YW5zOjM= -->
> "All tests pass" is not evidence when the same agent wrote both code and tests, so the tests must pass review before the code does: each new test should fail without the change, oracles should be exact, and no assertion should have been weakened. Coverage only shows that lines ran, not that the assertions would catch a wrong result.
> Ref: rules/08_ai-code-review.md, Common pitfalls (approving because the agent's own tests pass); deck class-08, "Review the agent's tests before its code"

## review-findings

Q: Under this course's finding contract, what must every code review finding contain?
- A file:line location, a claim, and a single risk score that merges severity and confidence into one number
- A claim about the defect, a suggested fix, and a note that the existing test suite still passes locally
- A file:line location, a claim, and a working exploit payload that proves the defect is really exploitable
- A file:line location, a claim, and a concrete failure scenario, with severity and confidence kept apart
<!-- YW5zOjM= -->
> A finding needs a location, a claim and a concrete failure scenario (inputs or state leading to a wrong outcome), with severity (impact if real) and confidence (probability it is real) on separate axes. Merging the two hides whether a finding is serious or merely likely; an exploit payload is explicitly forbidden, and nothing may be claimed about tests without observed output.
> Ref: rules/08_ai-code-review.md, Key concepts (The finding contract) and Common pitfalls
> Similar: rules/08_ai-code-review.md, Self-check question 1

Q: A team instructs its AI reviewer to "only report high-severity issues". Viewing the reviewer as a classifier over known defects, what is the effect, and how does the course's review rule respond?
- It trades recall for precision; the rule is to report all that survives verification, then rank it
- It raises recall and precision together; the rule is to keep that instruction so the bot stays quiet and specific
- It trades precision for recall; the rule is to accept the extra noise because missing a defect costs more
- It leaves recall unchanged since severity and confidence are separate axes; the rule is to filter by confidence
<!-- YW5zOjA= -->
> Filtering what is reported removes some true defects (lower recall) while cutting noise (higher precision). The repo's rule is to report everything that survives verification and rank afterwards, so nothing real is silently dropped. The instruction does not raise recall: it can only remove findings, never add them.
> Ref: rules/08_ai-code-review.md, Key concepts (Recall vs precision for reviewers) and Common pitfalls
> Similar: rules/08_ai-code-review.md, Self-check question 2

## review-pipeline

Q: A team wants its AI reviewer to flag formatting violations and type errors on every pull request. What does the layered review model recommend?
- Keep them in the AI layer, because a model can also explain each violation in prose the author understands
- Send them to the human layer, since formatting and typing reflect team taste that only people can judge
- Leave them to the formatter and type checker in CI, and never spend model tokens on what a tool decides
- Encode them as custom review rules with pack-id citations so the AI reviewer can apply them consistently
<!-- YW5zOjI= -->
> The first layer is deterministic: compiler, formatter, linter, type checker, tests and SAST. Anything such a tool decides should never reach the AI layer, which is reserved for specialist passes that need judgment and context. Custom rules are for team taste a tool cannot check, not for what a formatter already enforces.
> Ref: rules/08_ai-code-review.md, Key concepts (Layered review and risk-based oversight); Winters, Manshreck & Wright, *Software Engineering at Google* (2020), Ch. 20 Static Analysis
> Similar: rules/08_ai-code-review.md, Self-check question 3

Q: A pull request changes the authentication middleware and adds a database migration; CI and the AI reviewer are both green. Under risk-based human oversight, how should it be routed?
- High tier: a specialist human reviewer plus a threat model, because auth and migrations are high-risk signals
- Low tier: auto-merge is allowed, because green CI and a clean AI review already cover the risky paths
- Medium tier: one generalist human skims it, because the AI pass has already screened the security issues
- No human tier at all: a second AI reviewer with a security prompt replaces the person for this change
<!-- YW5zOjA= -->
> Routing depends on what the change touches, not on whether the automated layers are green. Auth, payments, migrations, concurrency, crypto and public APIs are high-risk signals that get a specialist human and a threat model. Treating a green AI review as approval is automation bias: the AI reviewer is a second opinion, not an owner.
> Ref: rules/08_ai-code-review.md, Key concepts (Layered review and risk-based oversight) and Common pitfalls; deck class-08, "Risk-based human oversight"
> Similar: rules/08_ai-code-review.md, Self-check question 8

## design-quality

Q: Two functions in different modules have identical bodies, but one encodes a tax rule and the other a shipping-fee rule that happen to coincide today. What does DRY, in the Pragmatic Programmer sense, say?
- They violate DRY because the text is identical, so they should be merged into one shared helper right away
- They violate DRY only if both sit in the same module, so moving one of them elsewhere resolves the issue
- They violate DRY because any repeated block is a smell, so an AI reviewer should always flag the duplication
- They are not a DRY violation, because DRY concerns duplicated knowledge and these encode two separate rules
<!-- YW5zOjM= -->
> DRY is about knowledge, not text. Two blocks that look the same but encode different business rules will change for different reasons; merging them creates a wrong abstraction that couples unrelated rules. One rule copied into three handlers is the real violation, whatever the text looks like.
> Ref: rules/08_ai-code-review.md, Key concepts (Design quality vocabulary) and Common pitfalls; Hunt & Thomas, The Pragmatic Programmer (1st ed.), ch 2 §7 The Evils of Duplication
> Similar: rules/08_ai-code-review.md, Self-check question 4

Q: A controller reads `order.Customer.Address.City`. What does the Law of Demeter say about this line?
- It is acceptable, because each property access is a plain getter and getters never create any coupling
- It couples the controller to the structure of several types; ask Order itself for the shipping city instead
- It violates DRY rather than Demeter, since the same chain probably appears in other controllers as well
- It is a performance smell, because each hop in the chain costs an extra database query at run time
<!-- YW5zOjE= -->
> The Law of Demeter says to call only your own methods, your parameters', objects you created and your direct components. A navigation chain ties the caller to the internal structure of every type along it, so any change to that structure ripples outward. The fix is to ask the object that owns the knowledge, e.g. an Order.ShippingCity() method.
> Ref: rules/08_ai-code-review.md, Key concepts (Design quality vocabulary) and Code patterns; Hunt & Thomas, The Pragmatic Programmer (1st ed.), ch 5 §26 Decoupling and the Law of Demeter

Q: A team wants to guarantee that the domain layer never depends on the infrastructure layer while agents keep generating code. Which approach does the course favour?
- Add the layering rule to the AI reviewer's prompt so it comments whenever a new import crosses the boundary
- Assign a human architect to read every pull request and reject any change that adds a cross-layer reference
- Write a fitness function: an architecture test run in CI that fails the build on that dependency
- Document the layering rule in the README so both agents and new team members read it before changing code
<!-- YW5zOjI= -->
> A fitness function is an automated check that an architectural property still holds, run in CI. A rule enforced by a failing build beats a rule in a prompt: the AI reviewer may miss or skip it, while the build cannot. Human review of every PR does not scale to high-volume generation.
> Ref: rules/08_ai-code-review.md, Key concepts (Design quality vocabulary); Richards & Ford, Fundamentals of Software Architecture, ch 6 (Measuring and Governing Architecture Characteristics)

Q: Which feature of a generated diff marks it as slop rather than merely an unfamiliar but valid style?
- A defensive branch for an impossible state, such as checking whether a parser that never returns None did so
- Early returns used where the team usually nests conditions, although both forms express the same logic
- A list comprehension written where nearby code uses explicit loops, with identical behaviour in both cases
- A standard-library function used where colleagues usually write a short helper that does the same thing
<!-- YW5zOjA= -->
> Slop is generated code that compiles and passes shallow tests but adds needless surface: speculative abstractions, defensive branches for impossible states, duplicated helpers, narrating comments, dead flexibility. The other options are differences of style with identical behaviour and no added surface. The review question for slop is "what would I delete?".
> Ref: rules/08_ai-code-review.md, Key concepts (Slop); deck class-08, "Typical smells of AI-generated diffs"
> Similar: rules/08_ai-code-review.md, Self-check question 7

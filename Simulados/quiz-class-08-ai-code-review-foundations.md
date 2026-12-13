---
quiz: "Class 08 — AI Code Review and Design Quality: foundations"
tags:
  foundations: "Foundations: the problem, what solved means, and how we know"
  formal-setup: "Formal definition of the problem"
  conditions: "Correctness and acceptance conditions"
  assumptions: "Working assumptions and what each one buys"
  formal-results: "How results are stated formally"
  empirics: "How results are measured and tested"
---

## foundations

Q: The course treats a code reviewer, human or AI, as a classifier over defects. Which pairing of the formal object and its success criterion matches that framing?
- The input is the reviewer's comment list, and success is measured by how many comments it writes per pull request
- The input is a diff with known or planted defects, and success is recall and precision of its findings against those defects
- The input is the diff alone, and success means the reviewer approves every change whose tests pass in continuous integration
- The input is the linked issue, and success is the share of pull requests the reviewer merges without asking a human
<!-- YW5zOjE= -->
> A reviewer is modelled as a classifier: its outputs (findings) are scored against a ground truth of known or planted defects, giving recall TP/(TP+FN) and precision TP/(TP+FP). Counting comments rewards noise, and "tests pass" is not a review criterion, since review exists to catch what tests miss.
> Ref: rules/08_ai-code-review.md, Key concepts (Recall vs precision for reviewers); Aula/class-08 deck, Measuring a reviewer: precision and recall

Q: An agent's pull request compiles and passes every test the same agent wrote. Under the course's definition of review, what is still undecided before it can be merged?
- Nothing that matters, because a green build plus passing tests is the acceptance condition the course sets for merging
- Only formatting, because the linter has not yet run and style is the last open question once the tests have passed
- Intent, design and risk: whether the change should exist, fits the system, and whether its tests are strong enough
- Only performance, because correctness is settled by the tests and review in this course is about speed and memory use
<!-- YW5zOjI= -->
> Tests check behaviour; review checks intent, design and risk. Tests written by the same agent can mirror the code or use weak oracles, so they must be audited first. Treating green tests as the acceptance condition is the listed pitfall of approving because the agent's own tests pass.
> Ref: rules/08_ai-code-review.md, Common pitfalls; Aula/class-08 deck, Where this sits and Review the agent's tests before its code

## formal-setup

Q: Under this repo's finding contract, which review comment is a well-formed finding?
- Orders.cs looks risky around the query; consider hardening it, severity high, confidence high, tests probably fail
- Orders.cs:42 has an issue; severity and confidence are both high, so the author should treat it as a blocker today
- Orders.cs:42 builds SQL from customer; input x' OR '1'='1 returns every order; severity high, confidence high
- Orders.cs:42 could be cleaner; the agent likely wrote it quickly, so a refactor would make the whole file more robust
<!-- YW5zOjI= -->
> The contract requires file:line, a claim, a concrete failure scenario (inputs or state leading to a wrong outcome), and severity and confidence on separate axes, with nothing claimed about tests without observed output. A finding without a scenario cannot be refuted, so it costs the author time.
> Ref: rules/08_ai-code-review.md, Key concepts (The finding contract); Aula/class-08 deck, Worked example 2

Q: How does the course define a custom review rule that an AI reviewer can apply and cite?
- A short, checkable statement with a reason and a check, such as flag any interpolated string passed to Query or Execute
- A broad value statement such as keep the code clean, which the model interprets case by case using its own taste
- A list of example pull requests the team liked, from which the reviewer infers the intended style without a rule text
- A severity threshold such as report only high issues, which keeps the reviewer focused on what matters most to the team
<!-- YW5zOjA= -->
> A rule is short, checkable, has a reason and a check, and can be cited by id; citing it turns an opinion into a shared standard. A vague value cannot be checked, and a severity threshold is not a rule at all: it silently trades recall for precision.
> Ref: rules/08_ai-code-review.md, Key concepts (Custom rules); Aula/class-08 deck, Custom review rules: concrete and checkable

## conditions

Q: When does the course say a new test written by an agent counts as evidence for its change?
- When it fails on the parent commit, passes with the change, and asserts exact values at the boundaries of the input
- When it passes on the agent's branch and its name describes the behaviour the issue asked the change to provide
- When it raises the line coverage of the changed file, since covered lines are lines whose behaviour has been checked
- When it uses the same helper the code uses to compute the expected value, so test and code always stay consistent
<!-- YW5zOjA= -->
> The acceptance condition for a test is that it discriminates: it must fail without the change, and its oracle must be exact (values, exceptions, side effects) rather than vague like is not None or greater than 0. Recomputing the expected value with the code's own logic is the mirrored-test smell.
> Ref: rules/08_ai-code-review.md, Common pitfalls; Aula/class-08 deck, Review the agent's tests before its code

Q: Two functions in different handlers have identical bodies, but one encodes a tax rule and the other a shipping rule that happen to coincide today. What does the DRY condition imply?
- They must be merged into one helper now, because identical text is exactly what the evils of duplication forbids
- They violate orthogonality rather than DRY, so the fix is to move both into a shared utilities module at once
- They are a Law of Demeter violation, because each handler reaches into the other's data through a shared body
- They are not a DRY violation, because DRY concerns duplicated knowledge, and these encode two separate rules
<!-- YW5zOjM= -->
> DRY (Pragmatic Programmer, section 7) is about knowledge, not text. Merging two different rules because they look alike creates a wrong abstraction that breaks when one rule changes. A single rule copied into three handlers is the real violation.
> Ref: rules/08_ai-code-review.md, Key concepts (Design quality vocabulary) and Common pitfalls; Aula/class-08 deck, Design quality under high-volume generation

## assumptions

Q: The layered pipeline runs deterministic checks first and spends model tokens only afterwards. What assumption makes that order sound?
- That models are more accurate than compilers and linters, so they should see the diff only after cheaper tools fail
- That linters, type checkers, tests and SAST decide their defects exactly, so a model adds cost and noise there
- That deterministic tools catch intent mismatch and cross-file invariants, so the model only has to check style
- That human reviewers read only what the AI flags, so the deterministic layer exists to shorten the AI's prompt
<!-- YW5zOjE= -->
> The assumption is that some properties are decided exactly by deterministic tools; spending a probabilistic reviewer on them adds cost and false positives. Intent and cross-file invariants are what deterministic tools miss, which is why the AI and human layers exist at all.
> Ref: rules/08_ai-code-review.md, Key concepts (Layered review and risk-based oversight); Aula/class-08 deck, A review workflow that scales; Winters, Manshreck & Wright, *Software Engineering at Google* (2020), Ch. 20 Static Analysis

Q: A team gives its AI reviewer only the changed lines, assuming defects live where code changed. What does that assumption cost?
- Nothing measurable, because a defect that the diff introduces is always visible inside the lines that the diff touches
- Defects whose evidence lies outside the diff, such as a caller that now passes null or a helper that already exists
- Only style findings, because formatting is the one property that depends on code outside the lines being changed
- Only security findings, because injection patterns can be judged solely from how the whole application is deployed
<!-- YW5zOjE= -->
> The further a defect's evidence lies from the diff, the less a diff-only reviewer sees it. Reuse, cross-file invariants and new coupling need repository context (Greptile's Beyond the Diff). Dropping that context buys cheaper prompts at the price of exactly the global defects.
> Ref: rules/08_ai-code-review.md, Key concepts (Layered review) and Common pitfalls; Aula/class-08 deck, What AI review catches and what it misses

## formal-results

Q: Which statement correctly gives the effect of instructing a reviewer to report only high-severity issues?
- Precision and recall both rise, because removing low-severity comments removes only the noise and no true defects
- Recall rises and precision falls, because the reviewer then searches harder and flags more possible defects overall
- Neither metric changes, because severity filtering only reorders the findings and leaves the set of reported ones intact
- Precision tends to rise and recall tends to fall, so the repo rule reports every verified finding and ranks them all afterwards
<!-- YW5zOjM= -->
> Filtering by severity at generation time trades recall for precision: real defects judged lower-severity are silently dropped. The repo's response is to report everything that survives verification and rank afterwards, so ranking, not suppression, controls the noise.
> Ref: rules/08_ai-code-review.md, Key concepts (Recall vs precision for reviewers); Aula/class-08 deck, Measuring a reviewer: precision and recall

Q: With afferent coupling Ca, efferent coupling Ce, instability I = Ce/(Ca+Ce), abstractness A and distance D = |A+I-1|, which statement is correct?
- A module with Ce = 0 has I = 0, so it is maximally stable, and if it is also concrete with A = 0 then D equals 1
- A module with many incoming and no outgoing dependencies has I near 1, so it is unstable and cheap to change safely
- A module with I = 1 and A = 1 sits on the main sequence, since D is zero whenever both quantities reach their maximum
- A module with Ca = Ce has I = 1, so every module whose fan-in equals its fan-out is maximally unstable by definition
<!-- YW5zOjA= -->
> With Ce = 0, I = 0/(Ca+0) = 0: nothing it depends on can force it to change, so it is stable. If A = 0 then D = |0+0-1| = 1, the zone of pain: stable and concrete, hard to change. I = 1 and A = 1 give D = 1, the zone of uselessness; Ca = Ce gives I = 1/2.
> Ref: rules/08_ai-code-review.md, Key concepts (Modularity metrics); Aula/class-08 deck, Design quality under high-volume generation

## empirics

Q: A lab plants 10 defects; the bot writes 25 comments, of which 7 hit planted defects and 2 flag real unplanted issues. Which reading follows?
- Recall is 7/25 and precision 0.7, and with ten planted defects the result is precise enough to rank reviewers
- Recall is 0.9 and precision 0.36, since unplanted real issues count as hits against the ten planted defects
- Recall is 0.7 and precision 9/25, and with ten planted defects this run is a smoke test with wide uncertainty
- Recall is 0.7 and precision 7/25, since real unplanted issues are false positives when the truth set is planted
<!-- YW5zOjI= -->
> Recall = planted defects flagged / D = 7/10. Precision = useful comments / all comments = 9/25, counting the two real unplanted issues as useful. With D = 10 the error bars are wide, so one run is a smoke test, and recall should also be reported by defect type.
> Ref: rules/08_ai-code-review.md, Key concepts (Recall vs precision for reviewers); Aula/class-08 deck, Measuring a reviewer: precision and recall

Q: A team ranks AI reviewers by how many comments each writes per pull request. Which threat to measurement does that create?
- None of note, since a reviewer that writes more comments has necessarily read more of the diff and found more defects
- Contamination: the reviewer has seen the pull requests during training, so its comment counts are inflated by memory
- Selection bias: only large pull requests get comments, so the count mostly reflects diff size rather than reviewer skill
- Goodhart drift: comment volume rewards nits, precision falls, people stop reading the bot, and real recall collapses
<!-- YW5zOjM= -->
> Comment count is not recall or precision against known defects; optimising it rewards noise. Low precision is not harmless: people stop reading the bot, so its effective recall collapses. The fix is to score against planted defects, per defect type.
> Ref: rules/08_ai-code-review.md, Common pitfalls; Aula/class-08 deck, Measuring a reviewer: precision and recall and Pitfalls

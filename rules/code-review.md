---
id: code-review
title: Code review
tier: 2
applyTo: ""
skills: [pr-review, secreview]
owner: repo-owner
---

Rules for producing a review, whether by a human or an agent. The failure modes of
automated review are distinctive: it is confidently wrong, it is voluminous, and it
comments on style while missing the race condition.

## Non-negotiable

1. **Every finding states a concrete failure scenario**: specific inputs or state →
   the wrong behavior that results. Not "this could be a problem".
   *Why:* a finding without a scenario cannot be triaged, reproduced, or refuted, so it
   costs the author time and teaches nothing. It is also the discipline that eliminates
   most false positives — a hypothesis you cannot make concrete is usually wrong.
   *Check:* each finding has `file:line`, a claim, and inputs → outcome.

2. **Verify before reporting.** Read the surrounding code, the callers, and the tests.
   Confirm the defect is reachable and not already handled elsewhere.
   *Why:* the dominant cost of automated review is reviewer time spent dismissing
   findings that a second look would have removed.

3. **Attach severity and confidence separately.** Severity = impact if real.
   Confidence = probability it is real. A high-severity, low-confidence finding is
   worth reporting, clearly labeled.
   *Why:* collapsing them into one axis loses the distinction between "certainly a typo"
   and "possibly a data-loss bug".

4. **Report everything that survives verification, including uncertain findings.** Do
   not pre-filter for importance; filter in a later pass.
   *Why:* instructions to report only high-severity issues measurably *reduce* recall on
   current models — they obey, and real defects go unreported. Coverage first, ranking
   second.

5. **Never claim a test passes, a build succeeds, or a behavior holds without having
   observed it in tool output.**

6. **Security findings never include a working exploit payload** in the review. Describe
   the class, the reachable path, and the fix.

## Prefer

7. Review in passes with distinct objectives rather than one pass looking for
   everything: correctness → security → data/concurrency → performance → tests →
   maintainability. A single pass reliably degrades into style comments.

8. Rank the output: blocking defects, then non-blocking defects, then suggestions.
   State explicitly what would block a merge.

9. Cite the rule (`pack-id#n`) when a finding is a rule violation. It converts opinion
   into a shared, editable standard — and if there is no rule, that is a signal to add
   one rather than to argue.

10. Read the diff *in context*. A diff-only review cannot see the caller that now
    passes null, the invariant established two functions up, or the lock the new code
    should have taken.

11. Say plainly when a check could not be performed — no test coverage available, the
    dependency is opaque, the migration cannot be evaluated statically. A silent gap
    reads as a pass.

12. Prefer one high-value finding well-explained over ten shallow ones. Reviewer
    attention is the scarce resource, and a noisy review gets skimmed.

13. Approve when the change is good, and say why briefly. A review process that only
    produces objections trains people to route around it.

## Avoid

14. Style, formatting, and naming comments where a formatter or linter exists. If it
    matters, encode it in the tool; if it is not in the tool, it is a preference.

15. Rewriting the author's approach because you would have done it differently. Comment
    on defects, constraints, and stated requirements.

16. Findings whose evidence is "this looks suspicious" or which restate the code in
    prose.

17. Speculating about performance without a measurement. "This might be slow" is not a
    finding (`performance#1`).

18. Reviewing a 3,000-line diff as one unit. Ask for it to be split, or review it in
    coherent slices and say which slices you covered.

19. Duplicating one finding across every site. Report the pattern once with a
    representative location and the full list of sites.

20. Blocking on a matter of taste. Distinguish "this is wrong" from "I'd prefer".

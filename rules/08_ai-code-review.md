# Unit 08 - AI code review and design quality

> **Class** - 08 (deck: Aula/class-08/class-08-ai-code-review.pdf; lab: Labs/lab-08-ai-code-review/)
> **Main book** - Gamma, Helm, Johnson & Vlissides, *Design Patterns* (GoF), ch 1 (Introduction: designing for change), ch 2 (A Case Study: Designing a Document Editor); Hunt & Thomas, *The Pragmatic Programmer* (1st ed.), ch 2 §7 The Evils of Duplication, §8 Orthogonality, ch 5 §26 Decoupling and the Law of Demeter
> **Other refs** - Winters, Manshreck & Wright, *Software Engineering at Google* (2020) Ch. 9 Code Review, Ch. 19 Critique: Google's Code Review Tool, Ch. 20 Static Analysis; Ousterhout, *A Philosophy of Software Design* (2nd ed., 2021) Ch. 2 The Nature of Complexity, Ch. 4 Modules Should Be Deep, Ch. 5 Information Hiding (and Leakage); Fowler, *Refactoring* (2nd ed., 2018) Ch. 3 Bad Smells in Code; Richards & Ford, *Fundamentals of Software Architecture*, ch 3 (Modularity), ch 6 (Measuring and Governing Architecture Characteristics); Bell et al., *Agile Application Security*, ch 10 (Code Review for Security). Web: GitHub staff engineer, *How to review code effectively* https://github.blog/developer-skills/github/how-to-review-code-effectively-a-github-staff-engineers-philosophy/ · Cloudflare, *AI code review* https://blog.cloudflare.com/ai-code-review · Greptile, *How to build a code review agent* https://greptile.com/blog/how-to-build-a-code-review-agent · Graphite, *AI code review implementation best practices* https://graphite.dev/guides/ai-code-review-implementation-best-practices · *AI-Assisted Assessment of Coding Practices in Modern Code Review* https://arxiv.org/pdf/2405.13565 · SlopCodeBench https://scbench.ai
> **Model course** - CS146S F25 Wk 7 (Modern Software Support: AI code review; guest Tomas Reimers, Graphite) and F26 Wk 6 (Agentic Code Review; guest Silas Alberti, Cognition); Brown CSCI 1970KF "MVC, crits and code review" week

---

## Learning goals

- State what automated review reliably catches (local defects, missing checks, known
  anti-patterns, rule violations) and what it reliably misses (intent mismatch, cross-file
  invariants, product judgment, slow-burn design erosion).
- Write a review finding that can be triaged: location, claim, concrete failure scenario,
  severity and confidence kept separate.
- Design a review pipeline: deterministic checks first, specialist AI passes second,
  risk-based human review last.
- Encode team taste as **custom review rules** an agent can apply and cite.
- Judge design quality of high-volume generated code: duplication, coupling, cohesion,
  orthogonality, and recognize "slop".

## Key concepts

**Why review changes when code is cheap.** When an agent produces diffs faster than humans
can read them, review becomes the bottleneck and the main quality gate. The question moves
from "is this line right?" to "should this change exist, and does it fit the system?".

**The finding contract** (this repo's `rules/code-review.md`): every finding has `file:line`,
a claim, and a **concrete failure scenario** (inputs or state → wrong outcome); severity
(impact if real) and confidence (probability it is real) are reported on separate axes;
nothing is claimed about tests or builds without observed output. A finding without a
scenario cannot be refuted, so it costs the author time.

**Recall vs precision for reviewers.** Treat a reviewer (human or AI) as a classifier over
planted or known defects: recall $= \frac{TP}{TP+FN}$, precision $= \frac{TP}{TP+FP}$.
Instructions such as "only report important issues" trade recall for precision; the repo
rule says report everything that survives verification and **rank afterwards**.

**Review in passes.** One pass that looks for everything degrades into style comments.
Separate passes with one question each: correctness → security → data/concurrency →
performance → tests → maintainability. This repo's `/pr-review` skill
(`.claude/skills/pr-review/SKILL.md`) fans those passes out to the read-only `reviewer`
and `security-reviewer` subagents (`.claude/agents/`), each with the same diff range,
intent and output contract, then merges and ranks.

**Layered review and risk-based oversight** (F26 Wk 6 readings):
1. Deterministic layer: compiler, formatter, linter, type checker, tests, SAST.
   Never spend model tokens on what a linter decides.
2. AI layer: specialist reviewers with custom rules, given context beyond the diff
   (callers, tests, the linked issue). "Beyond the diff" is the Greptile argument: a
   diff-only reviewer cannot see the caller that now passes `null`.
3. Human layer, scaled by risk: auth, money, migrations, concurrency and public APIs get a
   human; a typo fix may not.

**Custom rules.** A rule is a short, checkable statement with a reason and a check
(`pack-id#n` citations, as in `rules/INDEX.md`). Citing a rule turns an opinion into a
shared standard; when a finding has no rule, that is a signal to add one (`/rulesmith`).

**Design quality vocabulary.**
- *Designing for change* (GoF ch 1): program to an interface, favour composition over
  inheritance, and encapsulate what varies. Its list of common causes of redesign is a
  ready-made review checklist.
- *DRY* (PP §7) is about knowledge, not text: two identical-looking functions that encode
  different business rules are not duplication; one rule copied into three handlers is.
- *Orthogonality* (PP §8): a change to one concern touches one module.
- *Law of Demeter* (PP §26): call only your own methods, your parameters', objects you
  created, and your direct components; chains like `a.B().C().D()` couple you to structure.
- *Modularity metrics* (FSA ch 3): cohesion, coupling (afferent $C_a$, efferent $C_e$),
  instability $I = \frac{C_e}{C_a + C_e}$, abstractness $A$, distance from the main
  sequence $D = |A + I - 1|$. FSA ch 6 shows how to govern such characteristics with
  automated **fitness functions** in CI.

**Slop.** Generated code that compiles and passes shallow tests but adds needless surface:
speculative abstractions, defensive branches for impossible states, duplicated helpers that
already exist elsewhere in the repo, comments that narrate the code, dead flexibility.
SlopCodeBench measures this kind of degradation. Review question: "what would I delete?"

**Security review** (Agile Application Security ch 10): review for security with explicit
checklists and focus on high-risk code (authentication, input handling, crypto), combined
with automated scanning; manual review does not scale to every line.

## Common pitfalls

- Letting the AI reviewer be the only gate. It is a second opinion, not an owner.
- Reviewing the diff in isolation: missed invariants live in unchanged code.
- Accepting a flood of low-confidence nits; reviewers then ignore the one real defect.
- Asking for "high-severity only" and silently losing recall.
- Approving because the agent's own tests pass; audit the tests first (Unit 07).
- Treating textual similarity as duplication and "fixing" it into a wrong abstraction.
- Measuring a reviewer on how many comments it writes instead of on recall and precision
  against known defects.
- Including a working exploit payload in a security finding (repo rule forbids it).

## Code patterns

Score a reviewer against planted defects (Python):

```python
def score(planted: set[str], reported: set[str]) -> dict[str, float]:
    """planted/reported: defect ids such as 'PR3:Orders.cs:42'."""
    tp = len(planted & reported)
    return {"recall": tp / len(planted),
            "precision": tp / len(reported) if reported else 0.0,
            "missed": sorted(planted - reported)}
```

A Law-of-Demeter smell an AI reviewer should flag, and the fix (C#):

```csharp
// Smell: the controller navigates the object graph.
var city = order.Customer.Address.City;

// Fix: ask the object that owns the knowledge.
public sealed class Order
{
    public string ShippingCity() => Customer.ShippingCity();
}
```

A deterministic gate before the AI pass (CI step, shell):

```bash
dotnet format --verify-no-changes && dotnet build -warnaserror && dotnet test
```

A custom review rule in the repo's format:

```markdown
7. Every public endpoint checks object ownership in the data-access layer.
   *Why:* missing object-level authorization is invisible in a controller diff.
   *Check:* grep handlers for `[Authorize]` without a repository-level owner filter.
```

## Self-check questions

1. Why does a finding without a concrete failure scenario cost more than it returns?
2. How do recall and precision of an AI reviewer change when you tell it to report only
   high-severity issues, and how does this repo's rule respond to that?
3. Which defects should never reach the AI layer because a deterministic tool decides them?
4. Give an example where two identical code blocks are *not* a DRY violation.
5. Compute instability $I$ for a module with $C_a = 6$ and $C_e = 2$; is it stable?
6. What context beyond the diff would a reviewer need to catch a null-dereference introduced
   by a changed return type?
7. Name three features that distinguish "slop" from merely unfamiliar style.
8. Which changes in your repo would you route to a mandatory human reviewer, and why?

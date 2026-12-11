---
name: pr-review
description: Multi-pass review of a pull request, branch, or diff using parallel
  specialist agents, merged and ranked into one report. Use for large, risky, or
  cross-cutting PRs, before merging anything touching auth, money, migrations, or
  concurrency, or when asked to review a PR properly.
---

# Complex PR review

For small diffs, review directly — spawning agents costs more than it returns. Use
this when the diff is large, spans subsystems, or carries risk that a single pass will
under-serve.

Read `rules/code-review.md` before starting. It governs finding format, severity,
confidence, and the "report everything that survives verification" rule.

## 1. Establish the diff and its shape

```bash
git fetch origin && git diff --stat origin/main...HEAD
git diff origin/main...HEAD --name-only
gh pr view <N> --json title,body,files,additions,deletions   # if a GitHub PR
```

Classify before reviewing — it decides which passes are worth running:

| Signal in the diff | Passes that matter |
|---|---|
| auth, crypto, payments, personal data, file/network I/O | security **and** compliance |
| migrations, schema, serialization formats | data integrity, rollback, compatibility |
| locks, async, channels, shared state | concurrency |
| C/C++/`unsafe`/FFI/P-Invoke | memory safety |
| hot paths, loops over large N, new queries | performance |
| market data, features, backtests, orders | quant correctness |

**Read the PR description and linked issue first.** A review that does not know the
intent can only check internal consistency, not whether the change is right.

## 2. Fan out

Spawn only the passes the classification selected. Each agent gets its own context, so
the reading they do never enters yours — that is the point.

| Pass | Agent | Question |
|---|---|---|
| Correctness | `reviewer` | Does it do what it claims, on every path including errors? |
| Security | `security-reviewer` | Reachable attack path? Obligations met? |
| Data & concurrency | `reviewer` | Loss, duplication, races, ordering, idempotency |
| Performance | `perf-profiler` | Measured regression on a real path |
| Quant | `quant-validator` | Lookahead, leakage, cost modelling |

Give every agent the same three things, or their reports will not compose:

1. The exact diff range (`origin/main...HEAD`) and the file list for its pass.
2. The PR's stated intent.
3. The output contract from `rules/code-review.md` — `file:line`, claim, concrete
   failure scenario, severity, confidence, rule citation.

Add to each prompt: **"Report findings with file:line references and a short summary.
Never paste file contents."** Without it, agents return the code and you have paid for
the fan-out twice.

Cap the fan-out at five. More agents on one diff produces overlap, not coverage.

## 3. Verify before merging the reports

Do this in the main loop; do not delegate it. Sub-agents are optimistic about their own
findings and cannot see each other's.

For each finding:

- **Reachable?** Confirm the path exists — open the file, check callers and guards.
- **Already handled?** A validator upstream, a constraint in the schema, a check in a
  base class.
- **Duplicate?** Two agents finding the same defect from different angles is one
  finding with two pieces of evidence.
- **Contradicted?** When two agents disagree, resolve it by reading the code, and say
  which was right.

Drop what fails verification. State how many findings you dropped and why — it is the
number that tells the author whether to trust the rest.

## 4. Report

```markdown
## Review: <PR title>
<scope reviewed: N files, M lines, commit SHA>

### Blocking (N)
[CRITICAL/CONFIRMED] src/pay/Settle.cs:142 — Ledger row and outbox row commit in
separate transactions, so a crash between them loses the event permanently.
  Scenario: process dies after `SaveChanges()` at :142, before :151. Payment is
  settled; no `payment.settled` event is ever published; downstream ledger diverges
  with no reconciliation path.
  Fix: move the outbox insert inside the transaction opened at :138.
  Rule: outbox-cdc#1

### Non-blocking (N)
### Suggestions (N)
### Coverage
Reviewed: ... | Not assessed: ... (and why)
### Dropped in verification: N findings (unreachable: 3, already handled: 2)
```

Rank by severity, then confidence. Blocking means it should not merge — say so
explicitly rather than implying it.

## 5. Optional: post to the PR

Posting is outward-facing and needs authorization for that specific PR. Ask first
unless already told to proceed.

```bash
gh pr comment <N> --body-file review.md
gh pr review <N> --request-changes --body-file review.md
```

## Failure modes

| Symptom | Cause | Fix |
|---|---|---|
| 40 findings, mostly noise | Verification skipped | Step 3 is not optional |
| Only style comments | No pass classification | Step 1 — a generic prompt yields generic output |
| Agents return file contents | Missing the "never paste contents" instruction | Add it to every prompt |
| Findings contradict | Different agents, different assumptions | Resolve in the main loop, state the resolution |
| Missed the cross-file bug | Each agent saw one file | Give the diff range, not a file list, for correctness |
| Review costs more than it saved | Fanned out on a small diff | Review directly under ~200 lines |

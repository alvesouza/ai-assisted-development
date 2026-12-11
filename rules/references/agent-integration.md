# agent-integration — reference

Loaded on demand from `rules/agent-integration.md`. Rules live there; this is the
detail needed to implement them.

## 1. Invocation shapes

| Shape | Latency budget | Survives disconnect | Use when |
|---|---|---|---|
| **Bounded sync** | < 5 s hard timeout | No | Single call, no tools, cheap fallback exists |
| **Streaming (SSE / WS)** | seconds to a minute | No — but partial output is delivered | User is watching; perceived latency matters |
| **Async job + poll** | unbounded | Yes | Long runs, batch, anything retryable |
| **Async job + webhook** | unbounded | Yes | Server-to-server, no client waiting |
| **Queue-backed** | unbounded | Yes | Bursty load, needs backpressure — see `scheduling.md` |

The default for anything agentic is **submit → run id → stream or poll**. It costs one
extra round trip and buys cancellation, resumption, independent scaling, and an
architecture that does not change when a run gets slower.

```http
POST /runs                     → 202 {run_id, status: "queued"}
GET  /runs/{id}                → {status, result?, error?, usage}
GET  /runs/{id}/events         → SSE stream of step events
POST /runs/{id}/cancel         → 202
POST /runs/{id}/approve        → 202   (resumes a paused run)
```

## 2. Run lifecycle

```
queued → running ⇄ waiting_approval
             ↓
   ┌─────────┼──────────┬───────────┬──────────┐
succeeded  failed  budget_exceeded cancelled  timed_out
```

Persist on **every** transition, before acting. A state that exists only in memory is a
run you lose on restart, and restarts happen mid-run by definition.

The run record, minimally:

```
run_id, idempotency_key, thread_id, tenant_id, user_id
status, created_at, started_at, ended_at
prompt_version, model_id, tool_schema_version
tokens_in, tokens_cached, tokens_out, tool_calls, iterations, cost
terminal_reason, fallback_used
```

`tokens_cached` separate from `tokens_in` is the one people omit and later need: a
rising uncached count at flat traffic is a cache invalidation, invisible in a total.

## 3. Budgets

Enforce all five, server-side, and return a typed error naming which was hit.

| Budget | Typical | Failure without it |
|---|---|---|
| Max iterations | 10–25 | Infinite tool loop |
| Max tool calls | 20–50 | Same, via a different path |
| Max tokens per run | model-dependent | Context-limit error at the worst moment |
| Wall clock | 60–600 s | Zombie runs holding resources |
| Spend per run | task-dependent | Unbounded invoice |

Plus per-tenant daily caps and per-user rate limits. Global caps alone let one tenant
consume everyone's capacity.

```python
class Budget:
    def charge(self, usage) -> None:
        self.spent += price(usage)
        self.iterations += 1
        if self.spent > self.max_spend:
            raise BudgetExceeded("spend", self.spent, self.max_spend)
        if self.iterations > self.max_iterations:
            raise BudgetExceeded("iterations", self.iterations, self.max_iterations)
```

Check **after each model call**, not only at the top of the loop — a single call can
exceed the remaining budget.

## 4. Identity and multi-tenancy

The confused-deputy problem is the defining security risk here. An agent holding service
credentials, reading attacker-influenced text, with tools that touch data — is an
escalation path.

```python
# WRONG — the tool can read anything the service can
def search_documents(query: str) -> list[Doc]:
    return db.query(Doc).filter(Doc.text.match(query)).all()

# RIGHT — authority comes from the caller, enforced at the query
def search_documents(query: str, *, ctx: CallerContext) -> list[Doc]:
    return (db.query(Doc)
              .filter(Doc.tenant_id == ctx.tenant_id)
              .filter(Doc.acl.any(ctx.principal_ids))
              .filter(Doc.text.match(query))
              .all())
```

Rules that follow:

- Thread the caller context to **every** tool. Never resolve it from the prompt.
- Scope the tool set by role — an agent should not be *offered* a tool the caller may
  not use.
- Key conversation state by `(tenant_id, thread_id)`, and check tenancy on read.
- Secrets never enter the prompt or the run record. Hold them host-side and substitute
  at egress.
- Log the caller identity on every tool invocation; that log is the audit trail.

## 5. Failure taxonomy

| Failure | Detect | Response |
|---|---|---|
| Provider 429 / overload | status code | Retry **one layer**, jittered backoff; then fall back to another model |
| Provider timeout | client deadline | Deadline shorter than the caller's; fail fast |
| Refusal | `stop_reason` / policy field | Typed error, not a crash; do not retry identically |
| Context exceeded | error type / precheck | Summarize or trim and retry once; else fail with guidance |
| Malformed structured output | schema validation | Retry once with the error appended; then fall back |
| Tool error | exception in tool | Return it to the model **as a tool result** — it can often recover |
| Tool loop | iteration counter | Terminate with `budget_exceeded` |
| Injection detected | guardrail / heuristic | Halt the tool call, log with the payload, alert |
| Downstream outage | circuit breaker | Open the breaker; deterministic fallback |

**Tool errors go back to the model; infrastructure errors do not.** A model can recover
from "file not found" by trying another path. It cannot recover from a 503, and
re-prompting it just spends money.

## 6. Latency UX

Perceived latency is driven by uncertainty more than duration.

| Technique | Effect |
|---|---|
| Stream tokens | Time-to-first-token becomes the felt latency |
| Stream **step events** ("searching…", "reading X") | Progress without output; the largest win for tool-using agents |
| Optimistic acknowledgement | Confirm receipt within ~100 ms, independent of the run |
| Skeleton / partial results | Preserves layout, avoids a jump — see `ux-design.md` |
| Cancel button that actually cancels | Requires the async shape; the reason it is worth the round trip |
| Show what it used | Sources and tools build warranted trust |

Do **not** show a raw token countdown or remaining-budget meter to the model. Models
that can see they are running low wrap up prematurely.

## 7. Rollout and evaluation

A prompt change is a deploy with no type system behind it. Treat it like one.

```
1. Eval set in CI          properties, not exact strings; blocks merge on regression
2. Shadow                  new prompt runs alongside; decisions compared offline
3. Canary                  1–5% of live traffic, watched
4. Ramp                    with automatic rollback on the guard metrics
```

Guard metrics: refusal rate, schema-validation failure rate, tool-error rate, p95
latency, cost per run, fallback rate, and whatever task-level quality signal you have.

The eval set must include the unhappy paths — refusals, timeouts, tool errors, injected
content, ambiguous inputs, and the empty case. Testing only the happy path measures
nothing about production.

Keep prompts in version control, versioned, and referenced by id from the run record.
A prompt edited in a console is an unversioned production change.

## 8. Observability

Trace per run with `run_id` as the correlation id, and record:

- Prompt version, model id, tool schema version
- Tokens split **cached vs uncached**, in and out
- Cost, derived server-side from a price table you control
- Tool calls: name, duration, outcome, caller identity
- Iterations and terminal reason
- Fallback used, budget hits, guardrail triggers
- Latency: total, time-to-first-token, per-tool

Alert on: cost per run trending up, fallback rate, refusal rate, uncached-token ratio
rising at flat traffic, p95 iterations approaching the cap, and any budget-exceeded rate
above baseline.

Sample full prompts and responses at a low rate, redacted, with a short retention. You
will want them during an incident and you cannot reconstruct them afterwards.

## 9. Where the agent sits

```
client ──▶ API (auth, rate limit, idempotency) ──▶ queue ──▶ worker
                                                              │
                                    ┌─────────────────────────┼──────────────┐
                                    ▼                         ▼              ▼
                             run store (state)         tool layer      model provider
                             checkpointer            (caller authority)
```

- **API layer** owns auth, tenancy, rate limits, idempotency, and the run record. No
  model calls here.
- **Queue** gives backpressure and isolates a slow provider from request handling —
  `scheduling.md`.
- **Worker** runs the loop, enforces budgets, checkpoints.
- **Tool layer** is the security boundary; it holds credentials and applies the caller's
  authority.
- **Run store** is the source of truth for status. The client polls it, not the worker.

Side effects that must not be lost — sending an email, placing an order, writing a
ledger row — go through the outbox pattern, not a direct call from inside the agent
loop. The loop can be retried; the email cannot be unsent.

## 10. Pre-launch checklist

- [ ] Invocation shape matches the latency profile; timeout stated
- [ ] Idempotency key honoured end to end
- [ ] All five budgets enforced server-side, with typed errors
- [ ] Tools authorize with the caller's identity, at the query
- [ ] Tool set scoped by role
- [ ] Kill switch reachable without a deploy, and tested
- [ ] Deterministic fallback for every failure mode
- [ ] Prompt versioned; model pinned; both recorded per run
- [ ] Eval set in CI, including unhappy paths
- [ ] Cost per run measured, alerted, and capped per tenant
- [ ] Model output validated before reaching any sink
- [ ] PII redacted before persistence; retention set
- [ ] Traces carry cached-vs-uncached token split
- [ ] Irreversible side effects go through the outbox

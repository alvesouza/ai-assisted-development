---
id: agent-integration
title: Putting an agent into an application
tier: 2
applyTo: "**/{agents,ai,llm,assistant,copilot,inference}/**, **/*{Agent,Assistant,LlmService,AiService}*.{cs,py,ts,go,java}"
skills: [agentapp]
owner: repo-owner
---

`agents.md` covers what an agent system should look like. This covers what happens when
it has to sit behind an API, serve a user, spend money, and fail on a Tuesday.

An agent is a **long-running, non-deterministic, externally-dependent, unbounded-cost**
operation. Every rule here follows from one of those four properties.

## Non-negotiable

1. **Choose the invocation shape deliberately: bounded-sync, streaming, or async job.**
   Anything that can exceed a few seconds is not a synchronous request.
   *Why:* an agent turn is seconds to minutes and can retry internally. Holding an HTTP
   connection for it ties up a worker, hits every proxy timeout in the path, and gives
   the user a spinner with no exit.
   *Check:* the endpoint has a stated latency budget and a behaviour for exceeding it.

2. **Every run has a durable id, persisted state, and is idempotent on retry.**
   *Why:* clients retry, load balancers retry, users refresh. Without an idempotency key
   the second attempt re-executes side effects the first already performed — see
   `outbox-cdc#3`.
   *Check:* a client-supplied idempotency key maps to a run record before any tool
   executes.

3. **Tools execute with the end user's authority, never the service's.** Pass the
   caller's identity through and authorize at the tool boundary.
   *Why:* an agent with service-level credentials is a confused deputy — prompt
   injection through a retrieved document or a tool result then acts as your service
   account, across tenants.
   *Check:* the tool's data access is filtered by the caller's identity at the query,
   not by a prompt instruction.

4. **Hard budgets per run, enforced server-side**: max tokens, max tool calls, max
   iterations, max wall-clock, max spend. Exceeding one ends the run with a typed error.
   *Why:* a loop that cannot terminate is the default failure mode of a tool-using
   agent, and the bill is unbounded until someone notices.

5. **Model output reaching a shell, a query, a file path, a URL, or a rendered page is
   untrusted input** and gets the same validation and encoding as user input.
   *Why:* the model is a text generator, not a trust boundary. See `appsec#29`.

6. **Prompt version, model id, and tool schema version are recorded on every run.**
   *Why:* without them a production report cannot be reproduced, and you cannot tell
   whether a regression came from your change, a prompt edit, or a model update.

7. **A kill switch exists that stops new runs without a deploy**, and it is tested.
   *Why:* the failure you cannot wait for a deploy to fix is the one where the agent is
   spending money or taking wrong actions in a loop.

8. **Never place an agent inside a database transaction**, or hold a lock across a model
   call.
   *Why:* seconds-to-minutes of latency inside a transaction exhausts the connection
   pool and blocks unrelated work. Decide with the agent, then write in a short
   transaction.

## Prefer

9. **Async job with a stream or poll for progress** as the default shape for anything
   agentic: submit returns a run id immediately; the client streams events or polls.
   It survives disconnects, scales independently, and makes cancellation real.

10. **Stream intermediate state, not just tokens** — the tool being called, the step,
    partial results. Perceived latency is dominated by *uncertainty*, not duration.

11. **Human approval as a persisted state, not a blocking call.** The run pauses,
    persists, and resumes on approval — surviving a restart in between.

12. **Deterministic fallback when the agent fails or exceeds budget**: the previous
    behaviour, a template, a queue for a human. Degrade to something, never to nothing.

13. **Difficulty routing** — attempt with a cheap model, escalate on failure or low
    confidence. Most requests do not need the frontier model, and the router is usually
    a classifier or a heuristic rather than another model call.

14. **An eval set gating prompt and model changes in CI**, asserting properties (schema
    valid, cites a source, refuses when it should) rather than exact strings.

15. **Shadow, then canary.** Run the new prompt or model alongside the current one,
    compare decisions offline, then route a small share of live traffic before full
    rollout. Prompt changes are deploys with no type system behind them.

16. **Per-tenant and per-user rate limits and spend caps**, not just global ones. One
    tenant's runaway loop must not consume another's capacity.

17. **Cache aggressively at the edges**: a stable prompt prefix for provider caching, a
    semantic cache for repeated questions with stable answers, and a plain result cache
    keyed on inputs where the operation is deterministic.

18. **Redact before persisting.** Store run inputs and outputs with PII removed or
    tokenized, and keep the retention period explicit — see `security-compliance.md`.

## Avoid

19. **Unbounded tool loops.** Every loop has a maximum iteration count and a terminal
    state on hitting it.

20. **Trusting the model to enforce authorization, rate limits, or business rules.**
    Prompt instructions are not controls; they are suggestions to a probabilistic
    system.

21. **Retries at three layers.** Framework, SDK, and HTTP client each retrying turns one
    failure into eight requests. Retry at one layer, with jitter and a cap.

22. **A single shared conversation store keyed only by user.** Concurrent sessions
    interleave and corrupt each other's history; key by thread, not by user.

23. **Silent degradation.** If the agent fell back, hit a budget, or truncated context,
    the response says so and the trace records it.

24. **Exposing raw model errors to end users.** They leak prompts, model names, and
    internal structure. Map to a typed, user-safe error.

25. **Evaluating only the happy path.** The interesting failures are refusals, timeouts,
    tool errors, and injected content — the eval set includes all four.

**Reference:** `rules/references/agent-integration.md` — invocation shapes compared,
run lifecycle and state machine, budget enforcement, identity and multi-tenancy, failure
taxonomy with responses, rollout and evaluation, observability fields, and latency UX.
Load it when implementing; the rules above stand on their own.

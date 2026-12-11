---
name: agentapp
description: Ship an LLM agent inside a real application — choosing between a provider
  SDK, LangChain, and LangGraph; API shape, run state, budgets, tool authorization, RAG,
  evals, and rollout. Use when adding AI features to an application, building a chain or
  graph, or when an agent is slow, expensive, looping, or unsafe in production.
---

# Agents in applications

Two packs, loaded as needed:

- `rules/agent-integration.md` — the production surface: API shape, run state, budgets,
  authorization, failure, rollout. Framework-independent.
- `rules/langchain.md` — LangChain and LangGraph specifically.

For the *shape* of the agent system itself — how many agents, what delegates to what —
`agents.md` and `/agentforge`.

## 1. Do you need a framework, and which layer

| Task | Use |
|---|---|
| One prompt → response | Provider SDK |
| Structured extraction | Provider SDK + native structured output |
| Tool loop, failure is cheap | SDK tool-runner, or `create_agent` |
| Tool loop that must survive a crash or pause for a human | **LangGraph** |
| Branching, loops, retries across steps | **LangGraph** |
| Runtime provider swap | LangChain abstraction |
| Document loading and splitting | LangChain loaders |
| Retrieval on a hot path | Your own |

The pattern worth knowing: **LangGraph for the runtime, provider SDK inside the nodes.**
You get durability, checkpointing, and interrupts while keeping byte-level control of
the request — including cache breakpoints, which a framework that assembles messages for
you can invalidate invisibly. It is not the default the tutorials show.

## 2. Decide the invocation shape before writing the endpoint

Anything agentic defaults to **submit → run id → stream or poll**. One extra round trip
buys cancellation, resumption, independent scaling, and an architecture that does not
change when a run gets slower.

Bounded-sync is only for a single call, no tools, with a cheap fallback.

## 3. The four properties everything follows from

An agent is **long-running**, **non-deterministic**, **externally dependent**, and
**unbounded in cost**. Before shipping, each has an answer:

| Property | Needs |
|---|---|
| Long-running | Async shape, durable run state, resumable, cancellable |
| Non-deterministic | Versioned prompts, eval gate, shadow/canary, deterministic fallback |
| Externally dependent | Timeouts, one retry layer, circuit breaker, typed errors |
| Unbounded cost | Five budgets enforced server-side, per-tenant caps, kill switch |

## 4. The security shape

The confused deputy is the defining risk: an agent with service credentials, reading
attacker-influenced text, holding tools that touch data.

- Tools execute with the **caller's** authority, enforced at the query — never by a
  prompt instruction.
- Scope the offered tool set by role.
- Retrieved documents and tool results are untrusted input (`appsec#27`).
- Model output reaching a shell, query, path, or page is untrusted input (`appsec#29`).
- Irreversible side effects go through the outbox, not a direct call inside the loop.

## 5. Diagnosing a misbehaving agent

| Symptom | Look at |
|---|---|
| Cost climbing | Uncached-token ratio; unbounded history; `k` too large; no difficulty routing |
| Loops until the cap | Tool returning ambiguous errors; missing terminal condition |
| Slow, users complain | Not streaming step events; sync shape; no time-to-first-token metric |
| Works locally, wrong in prod | Prompt not versioned; model floated; retrieval index differs |
| Occasionally does something alarming | Tool authority is the service's, not the caller's |
| Answers ignore retrieved context | Retrieval and generation not evaluated separately |
| Fails hard on provider blips | Retries at three layers, or none; no deterministic fallback |

## 6. Before launch

Run the checklist at the end of `rules/references/agent-integration.md`. The items most
often missed: budgets enforced *server-side*, tool authorization at the query, a kill
switch reachable without a deploy, and evals that include refusals and injected content
rather than only the happy path.

## Report

State the invocation shape, the budgets, where tool authority comes from, and what
happens on failure. An agent feature described without those four has not been designed,
only demonstrated.

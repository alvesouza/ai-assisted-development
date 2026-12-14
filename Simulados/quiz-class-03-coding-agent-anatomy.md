---
quiz: "Class 03 — Anatomy of a Coding Agent: concepts"
tags:
  foundations: "Foundations: tools, permissions, context growth and the edit guarantee"
  loop-harness: "The loop, the harness and stop conditions"
  tools-context: "Tool output, context and subagents"
  design-measurement: "Workflows vs agents, and measuring an agent"
---

## foundations

Q: In the course's harness a tool is a name, a description and an input schema that the model reads, plus an implementation $h$ that only the harness runs. Before $h$ runs, the harness evaluates a permission predicate $\mathrm{allow}(\text{name},\text{input})\in\{\text{yes},\text{no},\text{ask}\}$. The predicate returns no for one call. What happens next?
- The run ends at once with the status "denied", since a refused call means the model's plan can no longer reach its goal
- The harness returns a `tool_result` saying the call was denied and why, and the model can react to it on its next call
- The harness drops the call from the transcript without a word, so the model is not tempted to argue with the rule
- The model re-executes the call on its own side, since the predicate governs only calls that run on the user's machine
<!-- YW5zOjE= -->
> Every path through the permission flow ends in a `tool_result`: a denied call is an observation, not a stop, and the model can propose something else on the next call. Dropping the call breaks the message contract (every `tool_use` id needs a result). The model never executes anything: it only requests calls, and every effect passes through the harness.
> Ref: rules/03_coding-agent-anatomy.md, Key concepts (The loop; Core tools); Aula/class-03 deck, "Definition 5: tools, tool surface, permission predicate", "A permission decision flow (our harness)" and "The same loop as a state machine"

Q: A harness keeps an append-only history: every model call re-sends a standing prefix of $n_0$ tokens (tools, system prompt, memory, task) plus all earlier turns, and each turn appends $\Delta$ tokens (the assistant message and its tool results). What is the total number of input tokens $I(T)$ billed over $T$ model calls?
- $I(T)=T\,n_0+\Delta\,T$, linear in $T$, since each call adds only its own $\Delta$ new tokens to the bill
- $I(T)=n_0+\Delta\,T(T-1)/2$, since the standing prefix is billed once and only the history is re-sent
- $I(T)=T\,(n_0+\Delta)$, since every call carries the prefix and exactly one turn of history alongside it
- $I(T)=T\,n_0+\Delta\,T(T-1)/2$, quadratic in $T$, since call $t$ re-sends $n_0+(t-1)\Delta$ tokens
<!-- YW5zOjM= -->
> By induction $n_t=n_0+(t-1)\Delta$, and a stateless model is billed its whole context on every call, so $I(T)=\sum_{t=1}^{T}n_t=Tn_0+\Delta\sum_{s=0}^{T-1}s$. The history term is quadratic in $T$: doubling the turns more than doubles the input. Truncating tool results bounds $\Delta$; prompt caching makes the repeated prefix cheaper but does not shrink it; compaction and context editing break the append-only hypothesis on purpose.
> Ref: rules/03_coding-agent-anatomy.md, Key concepts (The loop); Aula/class-03 deck, "Proposition 3: context and cost grow with turns" and "Proposition 3 in numbers, and how to bound it"

Q: An edit tool receives a file text $s$, a non-empty string $p$ (the old text) and a string $q$ (the new text). It writes $s'=s[{:}i]\,q\,s[i{+}|p|{:}]$ only when $p$ occurs in $s$ exactly once, at index $i$; otherwise it writes nothing and returns an error. Which guarantee follows, and why is this safer than `write(path, content)`?
- Either exactly the span $[i,i+|p|)$ changes or the file is unchanged, so a stale or invented $p$ fails loudly
- The file always ends up containing $q$, since a missing or repeated $p$ is replaced at its first match instead
- Every occurrence of $p$ is replaced at once, so the edit stays consistent across the whole file in one step
- The file is re-run through the test suite after each write, so a wrong replacement is rolled back on its own
<!-- YW5zOjA= -->
> If $p$ occurs once, $s'$ agrees with $s$ before and after the occurrence by construction; if it occurs zero times (stale read, hallucinated line) or two or more times (ambiguous), nothing is written. So the edit changes one span or nothing. `write` has no such guarantee: every line the model misremembers is silently changed, and the whole file is paid as output tokens. The tool runs no tests; verification still comes from `bash`.
> Ref: rules/03_coding-agent-anatomy.md, Key concepts (Core tools); Aula/class-03 deck, "Edit: the exact-match contract" and "Worked example 2: (c) answer and interpretation"; Yang et al., SWE-agent

## loop-harness

Q: In a tool-calling coding agent, which component actually executes a requested shell command?
- The model, which runs the command on the provider's servers and writes the output into its reply
- The provider's API, which runs every requested command in a shared sandbox before it responds
- The harness, which receives the requested call, decides whether to run it, and returns the result
- The operating system, which intercepts the model's text and runs any line that looks like a command
<!-- YW5zOjI= -->
> The model never touches your machine: it emits a `tool_use` block requesting a call, and your harness decides whether and how to run it, then returns a `tool_result`. No arrow goes from the model to the environment, so "the agent deleted my files" always means "the harness ran a command it was allowed to run": fix the permission, not the prompt.
> Ref: rules/03_coding-agent-anatomy.md, Key concepts (The loop); Aula/class-03 deck, "The agent loop" and "The boundary: model, harness, environment"; Berryman & Ziegler, *Prompt Engineering for LLMs* (2024), Ch. 8 Conversational Agency ("LLMs Trained for Tool Usage")

Q: Besides the model ending its turn without any tool call, which stop conditions should a harness enforce on an autonomous loop?
- A step budget, a token or cost budget, and the option for a human to interrupt the run
- The model's own claim of success, a clean lint run, and a fixed time of day for each session
- A retry counter on the API client, a cap on log file size, and a pause between each step
- No extra condition, since a capable model reliably stops by itself once the task is done
<!-- YW5zOjA= -->
> Every autonomous loop needs hard ceilings: `max_iterations`, a token or cost budget (or a dollar cap), and a human stop; a repeat guard on the same failing command helps, with the step cap as the backstop. Without them a confused agent loops on the same failing command and burns budget. Trusting the model's own "I have fixed it" is a listed pitfall: a test result, not the agent, judges success.
> Ref: rules/03_coding-agent-anatomy.md, Key concepts (The loop) and Common pitfalls; Aula/class-03 deck, "Stopping, budgets and failure handling" and "Definition 6: budgets and terminal states"

Q: A harness allows at most $K$ model calls, caps each reply at $O$ output tokens, and executes at most $m$ tool calls per reply, each result truncated to at most $M$ tokens; the standing prefix is $n_0$ tokens. Which statement about the run, with $n_t$ the context size at call $t$, is correct?
- It ends after at most $K$ calls, but $n_t$ has no bound, since tool results are appended in full whatever their size
- $n_t$ is bounded by $n_0+K\,M$, but the run need not end, since the model can always emit one more tool call
- It ends after at most $K$ calls with $n_t\le n_0+(t-1)\,O$, since tool results do not count toward the context
- It ends after at most $K$ calls, and $n_t\le n_0+(t-1)(O+mM)$; dropping the truncation cap $M$ breaks the bound
<!-- YW5zOjM= -->
> The step counter rises by one per call and the loop exits at $K$, so the run terminates. Each turn appends at most $O$ tokens of reply plus $m$ results of at most $M$ tokens, so by the same induction as for context growth $n_t\le n_0+(t-1)(O+mM)$, and summing gives a worst-case bill you can state before running. Without the cap $M$ one `cat` of a large log breaks the bound; without $K$ nothing guarantees termination.
> Ref: rules/03_coding-agent-anatomy.md, Key concepts (The loop); Aula/class-03 deck, "Proposition 5: a capped loop terminates, with a bounded context" and "Budgets in numbers, and what a repeat guard misses"

## tools-context

Q: Late in a session an agent starts failing after it ran a test suite whose 20,000-line log went back into its context in full. Which harness change addresses the cause?
- Raise the step budget, so the agent has more turns to read through the whole log carefully
- Cap the tool output, return the tail or the first matches, and say that it was truncated
- Switch to a model with a larger window, so the full log fits with plenty of room to spare
- Remove the bash tool, so the agent can no longer run the tests that produce such long logs
<!-- YW5zOjE= -->
> Unbounded tool output flooding the context is a listed cause of late-session failures; the fix is truncation (exit code first, then the tail of logs, or the first N matches) with an explicit marker that it was cut, so the model can ask for less (`pytest -x -q`) instead of assuming it saw everything. A bigger window is the tempting answer, but capacity is not quality: long contexts degrade even when everything fits, and every later call re-sends the log.
> Ref: rules/03_coding-agent-anatomy.md, Common pitfalls; Aula/class-03 deck, "Read and search: design what comes back", "Pitfalls in the harness code" and "Failure modes, mapped to layers"; Huyen, *AI Engineering* (2025), Ch. 6 RAG and Agents (agent failure modes and evaluation)

Q: A parent agent can do a sub-task inline, appending $R$ tokens of tool results to its own history, or delegate it to a subagent that returns a report of $r<R$ tokens. After the sub-task the parent makes $T'$ further calls, each re-sending its whole context. What does delegation save the parent, and when does it pay?
- $R-r$ input tokens in total, paid once, so delegation pays for any sub-task whatever its size or what follows it
- $(R+r)\,T'$ input tokens, since the parent sends neither the sub-task nor the report, so a two-line lookup pays too
- $(R-r)\,T'$ input tokens, so it pays when $R$ is large and $T'$ long; the subagent's own loop costs tokens as well
- Nothing on input tokens, since the subagent's whole context is merged into the parent's when its report returns
<!-- YW5zOjI= -->
> Inline, every later parent context carries the $R$ tokens; delegated, it carries the $r$-token report instead, and each of the $T'$ later calls re-sends its context, so the saving is $(R-r)T'$. The subagent's own calls re-send *its* context, so a two-line lookup is cheaper inline. Only the report enters the parent ("subagents return findings, never contents"), which also keeps distractors out of the parent's context.
> Ref: rules/03_coding-agent-anatomy.md, Key concepts (Live material in this repo); Aula/class-03 deck, "Proposition 6: what delegation saves the parent" and "Subagents: a fresh context per sub-task"

## design-measurement

Q: You must apply the same known transformation to 200 files. Following Building effective agents, what should you build?
- A workflow with code-defined control flow, such as parallel calls with a validation step
- An autonomous agent, since it can discover by itself which files need the transformation
- A single call with all 200 files pasted in, since one request is the simplest possible setup
- A multi-agent team, since each agent can negotiate with the others about the file format
<!-- YW5zOjA= -->
> Start with the simplest thing that works: when the steps are known, a workflow you control (here parallelization: independent, identical subtasks) is predictable, cheap and testable. Agents are for open-ended tasks whose steps cannot be fixed in advance; they trade cost and latency for flexibility and compound errors over steps.
> Ref: rules/03_coding-agent-anatomy.md, Key concepts (Workflows vs agents); Aula/class-03 deck, "Workflows vs agents: who owns the control flow" and "In-class exercise 1 (L03 Q8): workflow or agent?"; Anthropic, *Building effective agents*

Q: An agent is run $n$ times on one task; run $j$ uses $c_j$ tokens, and $k\ge1$ of the $n$ runs pass the tests. Which estimator is the cost per completed task?
- $\frac{1}{k}\sum_{j\,\text{solved}}c_j$, the mean over solved runs, since a failed run produced nothing worth counting
- $\frac{1}{n}\sum_{j=1}^{n}c_j$, the mean over all runs, since every run is one equally likely draw of the agent's cost
- $\min_j c_j$ over the solved runs, since the cheapest success shows what the task costs once the agent knows the path
- $\frac{1}{k}\sum_{j=1}^{n}c_j$, all spend over the successes, since failed runs are part of the price of a success
<!-- YW5zOjM= -->
> To get one completed task you pay for every run, including the failures, so the estimator divides all spend by the number solved. The mean over solved runs hides the failures and makes an agent that fails expensively look cheap; the mean over all runs is cost per *run*, not per success. Report it next to the success rate $k/n$ with an interval, both decided by tests rather than the final message.
> Ref: rules/03_coding-agent-anatomy.md, Learning goals; Aula/class-03 deck, "Estimators: success rate and cost per completed task" and "Measuring an agent: what to record"; Huyen, *AI Engineering* (2025), Ch. 6 RAG and Agents (agent failure modes and evaluation)

---
quiz: "Class 03 — Anatomy of a Coding Agent: foundations"
tags:
  foundations: "Foundations: the problem, what solved means, and how we know"
  formal-setup: "Formal definition of the problem"
  conditions: "Correctness and acceptance conditions"
  assumptions: "Working assumptions and what each one buys"
  formal-results: "How results are stated formally"
  empirics: "How results are measured and tested"
---

## foundations

Q: Read the agent loop as a formal process with a state, a policy, actions, observations and a stopping rule. Which mapping onto a tool-calling coding agent is correct?
- State: the model's memory kept between calls; policy: the harness choosing the tools; observation: the model's reasoning; stop: a success claim
- State: the files on disk alone; policy: the permission rules in settings; observation: the system prompt; stop: a fixed number of edits made
- State: the system prompt; policy: the tool schemas; observation: the model's own text output; stop: the first tool call that returns an error
- State: the message list the harness resends; policy: the model picking text or tool calls; observation: tool results; stop: `end_turn`, budget
<!-- YW5zOjM= -->
> The model is stateless, so the state is the transcript the harness rebuilds and resends each turn. The model is the policy: it maps that state to text or `tool_use` blocks. The harness executes calls (gated by permissions) and appends `tool_result` blocks as observations. The loop stops on `end_turn`, a step or token budget, or a human interrupt; a tool error is data, not a stop.
> Ref: rules/03_coding-agent-anatomy.md, Key concepts (The loop); Aula/class-03 deck, "The agent loop" and "What crosses the loop"

Q: In AIMA's PEAS terms, a coding agent fixing a failing test has a performance measure P. Which description is right, and what does it imply for judging success?
- P is the number of tool calls the agent makes, fewer being better; success is a short run that ends without errors
- P is the agent's confidence in its fix as stated in its final message; success is a final message that says "fixed"
- P is that the tests pass and the diff is accepted; success is judged by running the tests, not by the agent's own claim
- P is the count of files the agent read before editing; success is a run in which every file was read at least once
<!-- YW5zOjI= -->
> PEAS fixes what "solved" means: P = tests pass and the diff is accepted, E = repository + shell (+ network), A = edit/write/bash tools, S = tool outputs. Because P is external, success is checked by a test result. Letting the agent judge its own success ("I have fixed it") is a listed pitfall; step counts and files read are costs, not the goal.
> Ref: rules/03_coding-agent-anatomy.md, Key concepts (Agent, AIMA ch 2); Aula/class-03 deck, "ReAct and the classical agent view"

## formal-setup

Q: An assistant turn contains two `tool_use` blocks with ids A and B, and the call for B raises an error in the harness. Which reply satisfies the message protocol?
- One user message with two `tool_result` blocks, for A and for B, with B's marked `is_error` and a hint to recover
- One user message with A's `tool_result` only, since B failed and a failed call has no result the model could use
- Two user messages, one per `tool_result`, each carrying its own `tool_use_id`, so the model reads them in order
- A's `tool_result` now and B's in a later user message after a silent retry, so the model only sees successful calls
<!-- YW5zOjA= -->
> The protocol is a contract: every `tool_use` id gets a matching `tool_result`, and all results of one assistant turn go back in a single user message. Errors are data, returned with `is_error`. Dropping B makes the model "remember" a call with no answer and possibly hallucinate one; splitting results across messages is a listed pitfall.
> Ref: rules/03_coding-agent-anatomy.md, Common pitfalls; Aula/class-03 deck, "What crosses the loop: the message protocol" and "Pitfalls"

Q: Which definition separates a workflow from an agent in the course's taxonomy?
- A workflow calls one model; an agent combines several models, each assigned to a different step of the task
- In a workflow your code fixes the path of LLM calls; in an agent the model picks the next step and tool in a loop
- A workflow has no tools; an agent is any LLM system that is allowed to call at least one tool during a task
- A workflow runs offline in batch; an agent talks to a user in a chat and answers each message as it arrives
<!-- YW5zOjE= -->
> The defining primitive is who owns the control flow. Workflows (chaining, routing, parallelization, orchestrator-workers, evaluator-optimizer) follow predefined paths in code and may call tools; an agent lets the model decide the next step from environment feedback. Number of models and interaction style do not define the difference.
> Ref: rules/03_coding-agent-anatomy.md, Key concepts (Workflows vs agents); Aula/class-03 deck, "Workflows vs agents"

## conditions

Q: The harness reads `stop_reason` after each model call. Under which value may it treat the reply's text as the final answer?
- `max_tokens`, since the model used its whole output budget and so has finished every step it planned for the task
- `tool_use`, since the text block placed before the call already holds the answer and the call only confirms it
- `end_turn`, since `tool_use` means calls are waiting for results and `max_tokens` means the text was cut off
- Any value, since `stop_reason` reports billing details and has no bearing on whether the content is complete
<!-- YW5zOjI= -->
> Checking `stop_reason` before reading content is a correctness condition of the loop: `tool_use` requires executing calls and continuing, `max_tokens` signals truncation, `refusal` signals a refusal, and only `end_turn` marks a turn the model chose to end. Treating truncated text as final ships half an answer.
> Ref: rules/03_coding-agent-anatomy.md, Key concepts (The loop); Aula/class-03 deck, "Stopping, budgets and failure handling"

Q: A coding agent ends its turn with "I have fixed the bug". Which condition must hold before you accept the fix?
- The failing test now passes when you run it, and the rest of the suite still passes, checked by running both of them
- The final message names the file and line it changed, showing the agent inspected the right code before ending its turn
- The loop ended on `end_turn` inside the step budget, showing that the agent converged on a correct fix by itself
- The diff is small, under twenty lines, showing the change was surgical and so cannot have broken anything else
<!-- YW5zOjA= -->
> Acceptance is defined by the performance measure, not by the agent's report: the target test passes and nothing else broke, both observed by running the suite. Ending cleanly within budget says the loop stopped, not that the fix is right; a small diff can still break callers.
> Ref: rules/03_coding-agent-anatomy.md, Common pitfalls; Aula/class-03 deck, "Lab brief"

## assumptions

Q: AIMA classifies a coding agent's environment as partially observable, sequential and stochastic. Which consequence for the agent's tool policy follows?
- It sees the whole repository at the start of each turn, so reading files first only spends tokens it never needs to spend
- Its actions have certain effects, so after an edit there is no need to run the tests to learn whether the change worked
- The world stays fixed while it works, so a plan made at the start can run to the end with no replanning after observations
- It knows only what it has read, so it must read before editing and check results after acting; unread edits are guesses
<!-- YW5zOjM= -->
> Each classification buys a rule. Partial observability: the agent sees only tool outputs, hence "read before edit". Stochastic and sequential: actions may not do what was intended, hence verifying after acting and replanning when observations contradict the plan (AIMA ch 11's execution monitoring). Drop these assumptions and the agent edits blind and never notices failure.
> Ref: rules/03_coding-agent-anatomy.md, Key concepts (Agent; Planning); Aula/class-03 deck, "ReAct and the classical agent view"

Q: A reviewer agent is defined with `tools: Read, Grep, Glob, Bash`, without Edit or Write, on the assumption that this makes it read-only. Does the assumption hold?
- It holds: without Edit and Write the model has no tool that changes a file, so the reviewer is read-only by construction
- It holds only on Windows, where a Bash tool cannot write into the repository, so the reviewer is read-only on that platform
- It fails: Bash can still write files (redirects, `sed`, `git`), so read-only needs Bash gated by permissions or a sandbox
- It fails only for new files: Bash can create them (`touch`, `echo >`) but cannot change existing ones, so tracked code is safe
<!-- YW5zOjI= -->
> With bash alone an agent can do everything; dedicated tools exist for safety, token efficiency and error messages, not as the only path to the filesystem. Removing Edit/Write narrows the obvious path but leaves shell writes open. Read-only needs the permission layer (allow/ask/deny on Bash), a PreToolUse hook, or a sandbox.
> Ref: rules/03_coding-agent-anatomy.md, Key concepts (Core tools; Live material in this repo); Aula/class-03 deck, "The core tool set"

## formal-results

Q: Which statement of SWE-agent's agent-computer interface result is correct and complete?
- Holding the interface fixed, larger models solved more tasks, so tool design matters only for small models short of capacity
- Across models and interfaces, a single bash tool solved the most tasks, since fewer commands meant fewer selection errors
- Holding the model fixed, raw human tools (full-screen editors, unbounded `cat`) did best, since the model was trained on them
- Holding the model fixed, LM-designed commands (windowed viewer, capped search, linted edits) solved more tasks than raw tools
<!-- YW5zOjM= -->
> The result is comparative with a stated control: the same model, a different interface. Its content: compact commands, a windowed viewer with line numbers, capped search output, an edit command whose linter rejects broken syntax, and explicit messages for empty output. Dropping the "same model" hypothesis turns it into a claim about model size, which it is not.
> Ref: rules/03_coding-agent-anatomy.md, Key concepts (Agent-computer interface); Aula/class-03 deck, "Agent-computer interfaces (SWE-agent, 2024)"

Q: Which rule for choosing between a workflow and an agent does the course take from *Building effective agents*?
- Use an agent whenever a task needs more than one model call, since any multi-step task gains from letting the model choose
- Use an agent only when steps cannot be fixed in advance and autonomy measurably helps; else the simplest thing that works
- Use a workflow only when the task is too large for one context window, and an agent in every other case that needs tools
- Use an agent whenever the model is strong enough, since errors no longer compound over steps once the model is capable
<!-- YW5zOjE= -->
> The rule has two conditions joined by "and": the steps are unpredictable *and* autonomy measurably helps. Otherwise climb the ladder from a single call with retrieval to code-defined workflows. Agents trade cost and latency for flexibility and compound errors over steps whatever the model; "agentic" is not a quality.
> Ref: rules/03_coding-agent-anatomy.md, Key concepts (Workflows vs agents); Aula/class-03 deck, "Workflows vs agents"

## empirics

Q: You want to show that a windowed `read_file` tool beats plain `cat` for your coding agent. Which experiment isolates the effect of the tool?
- The windowed tool with a newer model and `cat` with the old one, since a stronger model is needed to use the better tool well
- Same model, tasks, budgets and prompts, swapping only the read tool, with several runs per task and tests as the success check
- Each tool on its own task set chosen to suit it, since each interface has strengths that a shared task set would hide from view
- The agent asked after each run which tool it preferred, with votes counted, since the model is the user the interface is for
<!-- YW5zOjE= -->
> This is the SWE-agent design in miniature: hold everything fixed except the factor under test, repeat runs because outputs vary, and score with an external check. Changing the model confounds the comparison; different task sets break comparability; the agent's stated preference is not a measure of task success.
> Ref: rules/03_coding-agent-anatomy.md, Key concepts (Agent-computer interface); Aula/class-03 deck, "Agent-computer interfaces (SWE-agent, 2024)" and "Lab brief"

Q: After Lab 03 your minimal agent solved 5 of 5 tasks, each verified by tests and each run once. What is the main threat to concluding that the agent is reliable?
- Five small tasks run once each is a small sample with run-to-run variance; repeat runs and vary tasks before generalizing
- Counting steps and tokens per task, since an agent being measured spends fewer tokens than it would when it is not measured
- Verifying by tests, since the agent's own report of what it changed is a more faithful record of the work than any test is
- Declining some bash commands, since any declined command makes a run invalid and it must then be dropped from the count
<!-- YW5zOjA= -->
> The lab reports tasks solved out of 5, steps and tokens per task, and declined commands. As evidence of reliability it is thin: model outputs vary between runs (Class 01), so one run per task estimates a rate badly, and five hand-picked tasks may not represent harder work. Declined commands are part of the record, not grounds to drop a run.
> Ref: rules/03_coding-agent-anatomy.md, Learning goals; Aula/class-03 deck, "Lab brief"

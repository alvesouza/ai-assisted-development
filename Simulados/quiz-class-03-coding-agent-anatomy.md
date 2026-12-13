---
quiz: "Class 03 — Anatomy of a Coding Agent: concepts"
tags:
  agent-loop: "The agent loop and stop conditions"
  tools-aci: "Core tools and the agent-computer interface"
  agents-theory: "Workflows vs agents and the AIMA view"
---

## agent-loop

Q: In a tool-calling coding agent, which component actually executes a requested shell command?
- The model, which runs the command on the provider's servers and writes the output into its reply
- The provider's API, which runs every requested command in a shared sandbox before it responds
- The operating system, which intercepts the model's text and runs any line that looks like a command
- The harness, which receives the requested call, decides whether to run it, and returns the result
<!-- YW5zOjM= -->
> The model never touches your machine: it emits a `tool_use` block requesting a call, and your harness decides whether and how to run it, then returns a `tool_result`. That is why safety (path checks, confirmation, sandbox, budgets) is the harness's job, not the model's.
> Ref: rules/03_coding-agent-anatomy.md, Key concepts (The loop); Aula/class-03 deck, loop and message-shape frames; Berryman & Ziegler, *Prompt Engineering for LLMs* (2024), Ch. 8 Conversational Agency ("LLMs Trained for Tool Usage")

Q: Besides the model ending its turn without any tool call, which stop conditions should a harness enforce on an autonomous loop?
- The model's own claim of success, a clean lint run, and a fixed time of day for each session
- A step budget, a token or cost budget, and the option for a human to interrupt the run
- A retry counter on the API client, a cap on log file size, and a pause between each step
- No extra condition, since a capable model reliably stops by itself once the task is done
<!-- YW5zOjE= -->
> Every autonomous loop needs hard ceilings: `max_iterations`, a token or cost budget, and a human stop. Without them a confused agent loops on the same failing command and burns budget. Trusting the model's own "I have fixed it" is a listed pitfall: a test result, not the agent, judges success.
> Ref: rules/03_coding-agent-anatomy.md, Key concepts (The loop) and Common pitfalls; Aula/class-03 deck, stopping-conditions frame

Q: A tool call in the loop raises an exception inside the harness. What should the harness do with it?
- Return it as a tool result marked as an error, with a hint, so the model can recover
- Drop that tool call from the transcript, so the model is not distracted by a failure
- Crash the loop at once, since any exception means the model's plan is already invalid
- Retry the same call silently until it succeeds, and only then return the final output
<!-- YW5zOjA= -->
> Tool errors are data: return them as a `tool_result` with `is_error`, so the model can adjust. Dropping the failed call is a pitfall: every `tool_use` needs a matching result, otherwise the model "remembers" a call with no answer and may hallucinate one.
> Ref: rules/03_coding-agent-anatomy.md, Common pitfalls; Aula/class-03 deck, stopping-conditions and pitfalls frames

## tools-aci

Q: Why is an edit tool that replaces an exact, unique old string safer than a tool that rewrites the whole file?
- It runs the test suite after each change, so a wrong edit is reverted before anyone sees it
- It keeps a full backup of the file in the context, so the model can undo any change later on
- It yields small diffs that are cheap to verify, and it fails loudly if the old text is not unique
- It skips reading the file first, so the model spends fewer tokens before making the change
<!-- YW5zOjI= -->
> Exact-match replace keeps diffs small and reviewable, and a non-unique or missing `old` returns a precise error ("found 3 times; add context") instead of a silent wrong edit. It does not run tests by itself; verification still comes from the bash tool, and production policy is to read before editing.
> Ref: rules/03_coding-agent-anatomy.md, Key concepts (Core tools); Aula/class-03 deck, core tools table and `edit_file` code

Q: What was the main lesson of SWE-agent's agent-computer interface work?
- The interface the model uses changes results with the same model, so tools need design for LMs
- The model matters far more than its tools, so a bigger model fixes any problem with the interface
- Raw human tools such as a full-screen editor work best, since models were trained on their output
- A single bash tool beats every dedicated command, since fewer tools mean fewer selection mistakes
<!-- YW5zOjA= -->
> SWE-agent showed that with the same model, LM-friendly commands (a windowed file viewer with line numbers, search with capped results, an edit command whose linter rejects broken syntax, explicit messages for empty output) improve results. Tool design is UX design for a model. Raw `vim` or unbounded `cat` were built for humans and waste context.
> Ref: rules/03_coding-agent-anatomy.md, Key concepts (Agent-computer interface); Yang et al., SWE-agent

Q: Late in a session an agent starts failing after it ran a test suite whose 20,000-line log went back into its context in full. Which harness change addresses the cause?
- Raise the step budget, so the agent has more turns to read through the whole log carefully
- Switch to a model with a larger window, so the full log fits with plenty of room to spare
- Remove the bash tool, so the agent can no longer run the tests that produce such long logs
- Cap the tool output, return the tail or the first matches, and say that it was truncated
<!-- YW5zOjM= -->
> Unbounded tool output flooding the context is a listed cause of late-session failures; the fix is truncation (tail of logs, first N matches) with an explicit note that it was cut. A bigger window is the tempting answer, but capacity is not quality: long contexts degrade even when everything fits.
> Ref: rules/03_coding-agent-anatomy.md, Common pitfalls; Aula/class-03 deck, stopping-conditions and pitfalls frames

Q: An agent definition has the tools Read, Grep, Glob and Bash but no Edit or Write. Is that enough to stop it changing files?
- Yes, because a model can only change files through a tool whose name says that it edits
- Yes, because the Bash tool runs read-only in every harness unless Write is also granted
- No, because the Bash tool can still write or delete files unless a permission layer gates it
- No, because Grep and Glob can rename files whenever their pattern matches an existing path
<!-- YW5zOjI= -->
> With bash alone an agent can do everything, including writing files; dedicated tools exist for safety and token efficiency, not because bash is limited. The repo's `.claude/settings.json` allow/ask/deny lists and PreToolUse hooks are the layer that actually constrains bash.
> Ref: rules/03_coding-agent-anatomy.md, Key concepts (Live material in this repo; Core tools); Aula/class-03 deck, core tools frame

## agents-theory

Q: You must apply the same known transformation to 200 files. Following Building effective agents, what should you build?
- An autonomous agent, since it can discover by itself which files need the transformation
- A workflow with code-defined control flow, such as parallel calls with a validation step
- A single call with all 200 files pasted in, since one request is the simplest possible setup
- A multi-agent team, since each agent can negotiate with the others about the file format
<!-- YW5zOjE= -->
> Start with the simplest thing that works: when the steps are known, a workflow you control (prompt chaining, routing, parallelization) is predictable, cheap and testable. Agents are for open-ended tasks whose steps cannot be fixed in advance; they trade cost and latency for flexibility and compound errors over steps.
> Ref: rules/03_coding-agent-anatomy.md, Key concepts (Workflows vs agents); Anthropic, *Building effective agents*

Q: In AIMA's PEAS description of a coding agent that fixes failing tests, what are the agent's sensors?
- The repository and the shell that the agent works inside while it runs
- The tests passing and the diff being accepted by the human reviewer
- The edit, write and bash tools that the agent calls to change the repo
- The tool outputs, such as file contents, search hits and test results
<!-- YW5zOjM= -->
> PEAS for a coding agent: Performance = tests pass and the diff is accepted; Environment = repository + shell + network; Actuators = edit/write/bash tools; Sensors = tool outputs. The environment is partially observable because the agent only sees what it reads.
> Ref: rules/03_coding-agent-anatomy.md, Key concepts (Agent); Russell & Norvig, *Artificial Intelligence: A Modern Approach* (3rd ed., 2010), ch 2 Intelligent Agents

Q: How does AIMA's idea of execution monitoring, from planning and acting in the real world, show up in an LLM coding agent?
- The agent reads test output that contradicts its plan and replans in natural language
- The agent writes a formal STRIPS model of the repo before it is allowed to take an action
- The harness logs every step to a file so a human can audit the plan after the run ends
- The agent fixes its whole plan at the start and executes it without reading any results
<!-- YW5zOjA= -->
> Execution monitoring and replanning means noticing when the world does not match the plan and revising it; an LLM agent does this informally, replanning after each observation such as a failing test. It does not need a formal STRIPS model; that is classical planning, which the LLM agent replaces with natural-language plans.
> Ref: rules/03_coding-agent-anatomy.md, Key concepts (Planning); Russell & Norvig, *Artificial Intelligence: A Modern Approach* (3rd ed., 2010), ch 11 Planning and Acting in the Real World

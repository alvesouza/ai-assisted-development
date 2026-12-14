---
quiz: "Class 05 — Context Engineering and Agent-Ready Repositories: foundations"
tags:
  foundations: "Foundations: the problem, what solved means, and how we know"
  formal-setup: "Formal definition of the problem"
  conditions: "Correctness and acceptance conditions"
  assumptions: "Working assumptions and what each one buys"
  formal-results: "How results are stated formally"
  empirics: "How results are measured and tested"
---

## foundations

Q: Which formulation of the context-engineering problem matches the course's definition?
- Write one instruction that is clear enough (role, task, format, examples) that the agent never needs any further context during a long session
- At each step, choose the tokens in the window (instructions, tools, memory, files, history): the smallest high-signal set that makes the outcome likely
- Fill the window as close to its limit as possible (whole repository, all logs), since more tokens in context always give the model more to work with
- Pick the model with the largest window (one million tokens or more), since a big enough window makes the choice of what to include irrelevant
<!-- YW5zOjE= -->
> Context engineering differs from prompt engineering in scope (everything in the window) and in time (every step of a long-running agent). Context is a finite attention budget with diminishing returns: every added token competes with those already there (context rot). Capacity is not quality, so a bigger window does not remove the choice.
> Ref: rules/05_context-engineering.md, Key concepts (Context engineering); Aula/class-05 deck, "From prompt engineering to context engineering" and "Definition 1: the context of one call"; Huyen, *AI Engineering* (2025), Ch. 5 Prompt Engineering (context length and context efficiency)

Q: A memory file of $m$ tokens sits in the prompt prefix of a session with $T$ turns. What is its standing cost, and what does prompt caching change?
- $m$ token-turns, since the file is read once at session start and then stays in the model's memory for the rest of the session
- $m\cdot T$ token-turns; caching removes them from the bill entirely, and any edit to the file is merged into the cache in place
- $m\cdot T$ token-turns; caching discounts a stable prefix, but one changed byte early in it invalidates everything after it
- $m+T$ token-turns, since each turn adds one token of overhead to the file; caching applies only to the tool definitions
<!-- YW5zOjI= -->
> A token in the prefix is paid on every turn because the model is stateless and the prefix is resent, hence $m\cdot T$ (3,000 tokens over 50 turns is 150,000 token-turns). Caching is a prefix match that lowers the price of an unchanged prefix; it does not remove the tokens, and an early change breaks reuse for all that follows.
> Ref: rules/05_context-engineering.md, Key concepts (Standing cost × turns); Aula/class-05 deck, "Definition 2: segment lifetimes" and "How a session's context grows"

## formal-setup

Q: Breunig names four ways long contexts fail. Which pairing of failure and definition is correct?
- Poisoning: irrelevant tools are used because they are present; clash: history outweighs what the model learned in training
- Poisoning: a hallucination enters the context and is cited again; clash: parts of the context contradict each other
- Distraction: parts of the context contradict each other; confusion: a hallucination enters the context and is cited again
- Confusion: the long history outweighs training; distraction: superfluous content such as many tools is used anyway
<!-- YW5zOjE= -->
> Poisoning = an error enters and is re-referenced (a wrong API assumption repeated in every edit). Distraction = accumulated history outweighs training (the agent repeats earlier actions). Confusion = superfluous content is used anyway (an irrelevant MCP tool gets called). Clash = contradictions (CLAUDE.md says pytest, an old message says unittest).
> Ref: rules/05_context-engineering.md, Key concepts (How long contexts fail); Aula/class-05 deck, "How long contexts fail (Breunig, 2025)"

Q: Agent Skills implement progressive disclosure. What is in the context before a skill is used, and what loads later?
- Only the frontmatter `name` and `description` are always in context; `SKILL.md` loads when relevant, linked files on demand
- The whole `SKILL.md` body and its scripts are always in context, and only the frontmatter loads when the skill is invoked
- Nothing about the skill is in context until the user types its slash command, after which its whole folder is loaded at once
- The scripts are always in context, since the model must see the code to decide, and the description loads only on request
<!-- YW5zOjA= -->
> Progressive disclosure has three levels: a one-line description always present (so the model can decide relevance), the body when the skill applies, and scripts or references only if needed. This is why every active skill's description is a permanent cost, and why the course limits always-on skills.
> Ref: rules/05_context-engineering.md, Key concepts (Techniques: progressive disclosure); Aula/class-05 deck, "Skills: know-how loaded on demand"

## conditions

Q: A Claude Code Stop hook runs the tests and exits with code 2 when they fail, so the agent cannot end its turn. Which further condition must the hook check?
- The model's last message for the word "done", exiting 2 only then, so it runs only when the model claims success
- The size of the test log, exiting 0 when the log is long, so a big failure never floods the model's context window
- `stop_hook_active` in its JSON input, exiting 0 when set, so a turn the hook already extended cannot loop forever
- Its own runtime, exiting 2 after one minute whatever the result, so a slow suite can never block the session
<!-- YW5zOjI= -->
> The hook contract: JSON on stdin, exit 2 blocks (for Stop: blocks stopping) and stderr goes to the model. Without the `stop_hook_active` guard, a hook that keeps blocking forces an endless continue loop. Long output should be truncated, not used as a reason to pass; the decision must depend on the tests, not on wording or time.
> Ref: rules/05_context-engineering.md, Code patterns (Stop hook); Aula/class-05 deck, "Hooks: deterministic guardrails" and "Two hook scripts: a memory file asks, a hook enforces"

Q: Which condition should every line of a project memory file (CLAUDE.md or AGENTS.md) meet?
- It is phrased as a strong rule in capitals (CRITICAL, MUST), so the agent cannot rationalize past it in a busy session
- It repeats what the code already shows (module and function names), so the agent need not open the code to find them
- It is kept forever once written (an append-only log of decisions), so the file holds the team's full history of choices
- It is true of the repo now and checkable (a command that runs, a path that resolves), and says what the code does not show
<!-- YW5zOjM= -->
> Memory files are appended to the system prompt every session, so each line is a standing cost and a possible clash. Lines must be true and checkable (Lab 05 audits references that do not resolve) and add what cannot be inferred from the code. Accretion produces stale, self-contradicting files; pressure language makes models over-apply rules.
> Ref: rules/05_context-engineering.md, Key concepts (Memory files) and Common pitfalls; Aula/class-05 deck, "Memory files: CLAUDE.md and AGENTS.md"

## assumptions

Q: "Always run the tests before finishing" is written in CLAUDE.md, yet the agent skips it in busy sessions. Which assumption explains this, and what is the fix?
- Instructions are ignored once the file passes 100 lines; move the rule to the top and keep the whole file under 100 lines
- Instructions in capitals are obeyed and others are not; rewrite the rule as ALWAYS RUN THE TESTS in the memory file
- Instructions apply only in the first turn of a session; repeat the rule in each user message so that it stays in force
- Instructions are probabilistic and can be rationalized past; make the invariant a Stop hook that blocks while tests fail
<!-- YW5zOjM= -->
> "Hooks for invariants, prompts for judgment": a rule is a suggestion, a hook is code the harness runs on an event. Anything that must always hold (lint and test gates, forbidden paths, generated-file guards) belongs in a hook or CI; design taste stays a rule. Capitals make current models over-apply, not obey reliably.
> Ref: rules/05_context-engineering.md, Key concepts (Hooks vs rules); Aula/class-05 deck, "Pitfalls (1/2)"

Q: The main agent delegates a wide code search to a subagent. What does this buy, and what does it rely on?
- The files never enter the main context, relying on a brief that states goal, scope and return format
- Fewer total tokens across the run, relying on the subagent sharing the main context so that nothing is read twice
- Lossless transfer of every detail it read, relying on the subagent returning its full transcript at the end
- Lower latency and no risk of error, relying on the subagent being a stronger model than the main agent
<!-- YW5zOjA= -->
> Subagents are context isolation: their reading stays in their own window and only a short report returns. The brief is all they know, so it must state goal, scope and what to return. The costs are the reverse of the distractors: more total tokens, and a summary that can drop the detail you needed.
> Ref: rules/05_context-engineering.md, Key concepts (Techniques: subagents); Aula/class-05 deck, "Subagents as context isolation"; Huyen, *AI Engineering* (2025), Ch. 6 RAG and Agents (agents)

## formal-results

Q: Which statement captures the claim behind frequent intentional compaction (HumanLayer's ACE-FCA)?
- If the context is compacted automatically whenever it fills up, quality is preserved, since the summarizer keeps every detail of the session
- If all three phases (research, plan, implement) share one long session, the agent keeps the full history, so later phases never repeat research
- If compaction happens in the middle of debugging, the summary keeps the hypothesis under test, since it is the most recent item in context
- If each phase (research, plan, implement) starts from a reviewed file, not a transcript, utilization stays low and errors are caught cheaply
<!-- YW5zOjM= -->
> The claim has a condition (each phase starts fresh from a compact, human-reviewed artefact: `research.md`, `plan.md`, progress notes) and two consequences (low context utilization; human attention placed where a wrong line of research would become thousands of wrong lines of code). Auto-compaction and mid-debugging compaction are listed pitfalls.
> Ref: rules/05_context-engineering.md, Key concepts (Techniques: compaction); Aula/class-05 deck, "Frequent intentional compaction (HumanLayer ACE-FCA)"

Q: Which statement of how prompt caching matches requests is correct, and which prompt layout follows from it?
- It matches any repeated block wherever it sits (at any position $i$), so the order of content does not matter if blocks repeat
- It matches a prefix byte for byte, so a change at position $i$ invalidates all after $i$: stable content first, volatile last
- It matches the end of the prompt, so stable content belongs last and the volatile question belongs at the top of the prompt
- It matches by meaning, so a reworded but equivalent prompt still hits, as long as the instructions say the same thing
<!-- YW5zOjE= -->
> The cache is keyed on an exact prefix. Hence the layout rule: frozen material (system prompt, tool list, memory files) first, volatile content (dates, session ids, the question) last. A date at the top or a tool list changed mid-conversation invalidates the cache for everything after it.
> Ref: rules/05_context-engineering.md, Key concepts (Standing cost × turns) and Common pitfalls; Aula/class-05 deck, "Proposition 3: one volatile byte early in the prefix" and "The cache prefix, drawn"; Huyen, *AI Engineering* (2025), Ch. 9 Inference Optimization (prompt caching)

## empirics

Q: Lab 05 scores a repository's agent readiness before and after changes, and asks you to commit the scoring checklist, with its weights, before making any change. Why?
- So the weights cannot be tuned afterwards to flatter the change; fixing the measure first keeps the comparison honest
- So the agent can read the checklist during its run and steer its work toward the points awarded, which raises the final score
- So the score after the change can add new criteria for what was built, since the old criteria cannot see the new features
- So the committed checklist earns a point of its own, since having a checklist in the repo is itself a sign of readiness
<!-- YW5zOjA= -->
> Writing the metric down before the intervention is a guard against choosing the measure after seeing the result. Lab 05 pairs the score with an outcome measure: the same small task run before and after, with steps, tokens and test result. Changing criteria between scorings or letting the agent target the checklist would defeat the comparison.
> Ref: rules/05_context-engineering.md, Key concepts (Agent-ready repository); Aula/class-05 deck, "Scoring readiness: a checklist you can repeat", "Designing a comparison, and probes" and "Lab brief"

Q: You want to measure, and keep under control, the always-on context cost of a repository's agent setup. Which method fits the course?
- Count the lines of CLAUDE.md and keep it under a limit (say 200 lines), since lines measure the file's cost well enough for any model
- Ask the agent at the start of a session how many tokens its context holds, and log the answer it gives each time in a notes file
- Count the fixed prefix (system, tools, memory files, skill descriptions) with the provider's counter, and fail CI over a budget
- Time how long the first reply of each session takes, since latency rises in direct proportion to the size of the standing context
<!-- YW5zOjI= -->
> Cost is in tokens and the tokenizer is model-specific, so count with the provider's endpoint; this repo enforces its Tier-0 budget with `tools/token_report.py --budget`, and `/context` snapshots show how a session grows. Lines are not tokens; a model's statement about itself is not a measurement; latency mixes in output length and serving load.
> Ref: rules/05_context-engineering.md, Key concepts (Live material: this repo's own setup); Aula/class-05 deck, "What to measure about a context strategy" and "This repository, measured"

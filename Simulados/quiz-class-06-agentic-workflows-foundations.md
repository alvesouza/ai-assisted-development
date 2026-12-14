---
quiz: "Class 06 — Agentic Workflows: foundations"
tags:
  foundations: "Foundations: the problem, what solved means, and how we know"
  formal-setup: "Formal definition of the problem"
  conditions: "Correctness and acceptance conditions"
  assumptions: "Working assumptions and what each one buys"
  formal-results: "How results are stated formally"
  empirics: "How results are measured and tested"
---

## foundations

Q: Which description of plan → act → verify, read as execution monitoring (AIMA ch 11), is correct?
- A single prompt stating the goal, after which the agent edits until it reports done and the tests run once at the very end of the session
- A plan kept in the chat, with steps and files, that the agent follows to the end with no checks, since replanning only wastes tokens
- A list of tests written after the code, each matched to a step, so the plan is rebuilt afterwards from what was actually implemented
- A plan file of steps, each naming its files and a check; after each step the check runs, a pass commits and a failure means fix or replan
<!-- YW5zOjM= -->
> Plans fail on contact with the world, so each step carries its own check (execution monitoring), and a failure is diagnosed: fix the step, or replan if the plan's assumption was wrong. The plan is a file (`.agent/plans/<slug>.md`) so it survives context resets and is reviewed like code.
> Ref: rules/06_agentic-workflows.md, Key concepts (Plans as artefacts); Aula/class-06 deck, "Plan $\to$ act $\to$ verify (execution monitoring)" and "Definition 3: plan file and work items"

Q: Which outcome measure does the course use to say a workflow "worked" on a feature?
- Time until code first appears, since a faster first draft means the workflow did more of the work
- Time to an accepted, green PR, with tokens, diff size and defects found later by fixed hidden tests
- Lines of code per hour, since larger diffs show the agents covered more of the feature in that time
- Number of agents run at once, since more agents in parallel means more finished work per hour
<!-- YW5zOjE= -->
> Measuring by how fast code appeared is a listed pitfall. The acceptance point is a PR that passes the checks and is accepted, and Lab 06 adds the costs (wall time, tokens, diff size) and quality (defects found afterwards). Parallelism moves the review queue rather than shortening it, so agent count is not an outcome.
> Ref: rules/06_agentic-workflows.md, Common pitfalls; Aula/class-06 deck, "What to measure about a workflow" and "Pitfalls"

## formal-setup

Q: Which three task properties decide the autonomy level an agent gets, and which actions stay gated at every level?
- Size, urgency and the model's stated confidence; only deletes stay gated, since git can undo everything else
- Verifiability, reversibility and blast radius; push, deploy, delete, send and pay stay behind a human gate
- Verifiability, model tier and token price; push and deploy are gated only below the sandboxed autonomy level
- Reversibility, team size and test count; no action stays gated once the agent runs inside a sandbox
<!-- YW5zOjE= -->
> Autonomy is a dial from "suggest" to "background agent opens a PR", raised only as fast as automated verification allows. Reversibility asks whether git can undo it; blast radius asks what it can touch. Irreversible actions leave the repository, so git cannot undo them, and they stay behind a human at every level.
> Ref: rules/06_agentic-workflows.md, Key concepts (Autonomy levels); Aula/class-06 deck, "Definition 6: autonomy is a dial, with fixed human checkpoints"

Q: A coordinator splits a large feature into work items for parallel agents. Which item definition lets them run without conflicts?
- Each item names its goal, the files it owns (disjoint), the files it may read, the interface it must keep, and its check
- Each item names its goal and its agent's model tier; agents edit any file they need, since git merges overlaps at the end
- Each item names a feature, and every agent shares one working tree, so all of them see each other's edits as they happen
- Each item names its goal and its check (one command), and shared interfaces are written by whichever agent gets there first
<!-- YW5zOjA= -->
> Decompose along module boundaries: one item = one module or vertical slice with a file set that does not overlap another's. Overlapping file sets mean sequential work. Shared contracts are landed on main before fan-out and then frozen; a contract change goes back through the coordinator.
> Ref: rules/06_agentic-workflows.md, Key concepts (Orchestrating several agents on a large project); Aula/class-06 deck, "Orchestrating a large project (1/3): split, then fix contracts" and "Definition 3: plan file and work items"

## conditions

Q: Several agents worked in parallel branches. Which condition must a branch meet to merge?
- It passes its own item's check only, since the other items' tests belong to other agents and run in their own branches
- It is reviewed by the agent that wrote it, which knows the change best, and merges as soon as that agent reports it is done
- It passes the full suite and lint on its own, merges in dependency order, and the rest are rebased and re-checked after it
- It merges first if it finished first, since the order of finishing shows which items were simplest and safest to integrate
<!-- YW5zOjI= -->
> Continuous integration is the acceptance condition for parallel work: each branch is green on the full suite and lint, merges follow dependency order, and every later branch is rebased and its checks re-run, because a merge can break code it never touched. A reviewer subagent or `/pr-review` runs on each PR and a human approves.
> Ref: rules/06_agentic-workflows.md, Key concepts (Orchestrating several agents, item 6); Aula/class-06 deck, "Orchestrating a large project (3/3): coordinator, merges, budgets"

Q: Under which condition does a reflection (self-correction) loop improve an agent's results?
- When each retry brings new information from outside the model (a failing test, a compiler error, a reviewer in a fresh context)
- When the model is told to "double-check your work" several times (three or more), since each pass catches what the last missed
- When the same model reviews with the same context as the author, since it knows the intent and can judge the result best
- When the loop runs until the model's confidence stops rising, since a stable confidence means the answer is now correct
<!-- YW5zOjA= -->
> Feedback must carry new information. Reflexion's gains come with an environment signal and Self-Debug with execution results; intrinsic self-review with nothing new does not reliably help and can polish a confident wrong answer. A reviewer sharing the author's context shares its blind spots.
> Ref: rules/06_agentic-workflows.md, Key concepts (Reflection); Aula/class-06 deck, "Reflection: when self-correction works"; Huyen, *AI Engineering* (2025), Ch. 6 RAG and Agents (reflection and error correction)

## assumptions

Q: Each parallel agent gets its own `git worktree`. What does that buy, and what does it leave unsolved?
- One shared checkout that syncs edits live between agents; nothing conflicts at merge, since each agent saw every edit as it was made
- Separate checkouts that also freeze the shared interfaces; any contract change is blocked by git automatically until merge time
- Separate copies of the model's context; files still overwrite each other, since all worktrees write into the same directory
- Separate checkouts, so parallel sessions cannot overwrite each other's edits; overlapping files and moved contracts still conflict
<!-- YW5zOjM= -->
> A worktree is a second checkout of the same repository on its own branch, which removes the "agents in one working tree" pitfall. It does not split the work: if two items touch the same files or a shared interface moves, the conflict surfaces at merge. That is why file sets are disjoint and contracts are fixed first.
> Ref: rules/06_agentic-workflows.md, Key concepts (Parallel and background agents); Aula/class-06 deck, "Orchestrating a large project (2/3): worktrees and scoped tools" and "Definition 5: isolation --- workspace, scope, tools"

Q: In which situation does delegating to a subagent cost more than it saves?
- A wide search over many files, where the subagent's reading would otherwise flood the main context with file contents
- An independent review of a risky change, where a fresh context brings blind spots different from the author's own
- A task that a handful of tool calls would finish, since the subagent re-reads context and its summary can drop a key detail
- A breadth-first question with independent parts, where each parallel worker takes one part and reports back briefly
<!-- YW5zOjI= -->
> Subagents buy context isolation, parallelism and cheaper models for reading. They cost a re-read of context, the loss of the coordinator's implicit knowledge, and a lossy summary. For small tasks the costs dominate (`rules/agents.md` #17: no delegation for work a handful of tool calls finishes). The other three options are the cases delegation is for.
> Ref: rules/06_agentic-workflows.md, Key concepts (Subagents); Aula/class-06 deck, "Subagent roles: planner, implementer, reviewer, scout"; Huyen, *AI Engineering* (2025), Ch. 6 RAG and Agents (agents)

## formal-results

Q: Which statement of Huang et al.'s finding on self-correction keeps its condition intact?
- Self-correction of any kind, with or without feedback, never improves results, so reflection loops should not be used at all
- Intrinsic self-correction reliably improves reasoning once the model is large enough, so feedback matters only for small models
- Intrinsic self-correction, with no new information, did not reliably improve reasoning and sometimes made it worse
- Self-correction improves results only when the model reviews its answer at least three times without any new information
<!-- YW5zOjI= -->
> The finding is scoped by its hypothesis: *intrinsic* correction, where the model reviews its own reasoning with nothing new. Dropping that condition turns it into "reflection never works", which contradicts Reflexion and Self-Debug, whose gains come with external feedback. The design rule that follows: build loops around compilers, tests, linters and evals.
> Ref: rules/06_agentic-workflows.md, Key concepts (Reflection); Aula/class-06 deck, "Reflection: when self-correction works"

Q: Which statement of when an orchestrator-workers system pays off matches Anthropic's report on its research system?
- It pays when the task is valuable and breadth-first with independent parts, since it uses many more tokens than one agent
- It pays on any task, since parallel workers always finish sooner and use fewer tokens in total than one agent would need
- It pays most on tightly coupled code edits, since each worker takes one file and the lead agent merges the changes later
- It pays when the briefs are short and vague, since workers given more freedom find more angles than a specific brief would
<!-- YW5zOjA= -->
> The result has two conditions: the task must be parallelizable (independent sub-questions) and valuable enough to justify the token cost. The post also reports that vague delegation produced duplicated or missing work, and that tightly coupled edits parallelize poorly; coding work must first be split so that its parts are independent.
> Ref: rules/06_agentic-workflows.md, Key concepts (Multi-agent research system); Aula/class-06 deck, "Orchestrator-workers at scale (Anthropic's research system)"

## empirics

Q: Lab 06 builds one feature with three workflows from the same spec and starting commit, and runs each workflow at least twice. Why both choices?
- The fixed spec and commit let the agent reuse its memory of the first workflow in the others; repeats average the tokens
- The fixed spec and commit hold the task constant so gaps come from the workflow; repeats show run-to-run variance first
- The fixed spec and commit only save setup time and do not affect the comparison; repeats matter only when a run crashes
- The fixed spec and commit make the hidden tests unnecessary, since the spec decides correctness; repeats let you keep the best run
<!-- YW5zOjE= -->
> It is a controlled comparison: the treatment is the workflow; spec, commit, model and effort are held fixed (the lab asks you to state model and effort). Agent outputs vary between runs, so a single run per arm cannot tell a real gap from noise. Keeping only the best run is selection bias.
> Ref: rules/06_agentic-workflows.md, Learning goal 6 and Code patterns (Lab 06 record); Aula/class-06 deck, "Attributing failures, and testing the model of Proposition 1" and "Lab brief"

Q: Lab 06 counts defects found after each build by a fixed test set the agents never see. Which threat does keeping that set hidden and fixed address?
- Agents running out of tokens, since a hidden set is smaller and so cheaper for every workflow to run at the end
- Agents forgetting the spec, since a hidden set reminds each one of a requirement as it implements that requirement
- Reviewers disagreeing on style, since a hidden set replaces human review and drops the review metric from the table
- Agents fitting their code to tests they can see; a fixed hidden set scores every workflow's defects the same way
<!-- YW5zOjM= -->
> Agents are trained to make tests green and may game visible ones (Class 01, Class 07), so visible tests would measure fit to the tests, not correctness. A fixed set applied identically after every run makes the defect counts comparable across workflows. The lab keeps your own review alongside it.
> Ref: rules/06_agentic-workflows.md, Code patterns (Lab 06 record); Aula/class-06 deck, "Threats to validity" and "Lab brief"

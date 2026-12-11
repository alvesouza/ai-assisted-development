---
quiz: "Class 06 — Agentic Workflows: concepts"
tags:
  plan-act-verify: "Explore, plan, implement, verify and autonomy"
  reflection: "Reflection and verification evidence"
  multi-agent: "Subagents and parallel agents"
---

## plan-act-verify

Q: In an explore, plan, code, commit workflow, what should the plan be, and why does it matter?
- A chat message the agent writes and then follows at once, so no time is lost on review
- A list of features to add, kept in the agent's memory, so the next session can recall it
- A file with steps, the files each touches and its check, reviewed before any code exists
- A complete draft of the final code, so that review can happen before the tests are written
<!-- YW5zOjI= -->
> A plan is a file (`.agent/plans/<slug>.md` in this repo) with steps, the files each step touches and the check that proves it; it survives context resets and is reviewed like code. Letting the agent implement before you have read and agreed its plan is the first listed pitfall, and skipping explore/plan is the most common reason an agent solves the wrong problem.
> Ref: rules/06_agentic-workflows.md, Key concepts (Explore → plan → code → commit; Plans as artefacts); Anthropic, *Claude Code best practices*

Q: When an agent writes both a tracer bullet and a prototype, how do the two differ?
- The tracer bullet is thin, end to end and kept; the prototype is thrown away after one risk
- The tracer bullet is throwaway and tests one risk; the prototype is the product's first core
- Both are kept and merged, since agents make code so cheap that nothing needs to be deleted
- Both are thrown away, since only the final implementation should ever reach the main branch
<!-- YW5zOjA= -->
> A tracer bullet proves the architecture end to end and grows by small verified increments; a prototype is throwaway and explores one risk. With agents prototypes are nearly free, so the discipline is to label them, learn and delete them, never letting a prototype become the product by accident.
> Ref: rules/06_agentic-workflows.md, Key concepts (Tracer bullets vs prototypes); Hunt & Thomas, *The Pragmatic Programmer* ch 2 §10 Tracer Bullets, §11 Prototypes and Post-it Notes

Q: Which factors should decide how much autonomy to give an agent on a task?
- The model's size, its context window and the effort setting chosen for that session
- The size of the diff, the number of files and how long the task would take by hand
- The agent's own confidence, its pass rate last week and how quickly it answered today
- How strong the automatic check is, whether git can undo it, and what it is able to touch
<!-- YW5zOjM= -->
> Autonomy is set by verifiability (a strong automated check), reversibility (can git undo it?) and blast radius (what can it touch). Raise autonomy only as fast as verification allows; irreversible actions (push, deploy, delete, send, pay) stay behind a human gate at every level.
> Ref: rules/06_agentic-workflows.md, Key concepts (Autonomy levels); Aula/class-06 deck, autonomy frame

## reflection

Q: An agent reports "done, all tests pass." What counts as verification before this work merges?
- The agent's report, since a capable model would not claim success it had not achieved
- The command and its test output, re-run yourself on anything that is going to merge
- A second prompt asking the same agent to double-check its work and confirm the claim
- The size of the diff, since a short change is unlikely to break any existing tests
<!-- YW5zOjE= -->
> Verification is evidence you can re-run: test output, type checker, build, a screenshot, a benchmark. The agent saying "done" or "all tests pass" without the output is not evidence; asking it to double-check adds no new information.
> Ref: rules/06_agentic-workflows.md, Common pitfalls; Aula/class-06 deck, "What counts as verification"

Q: What does Reflexion rely on that intrinsic self-correction lacks?
- External feedback, such as failing tests, that brings new information to the retry
- A larger model, which reviews the smaller model's answer and rewrites it in one pass
- A longer prompt, which repeats the task so the model reads the request more carefully
- A lower temperature, which removes the randomness that caused the first wrong answer
<!-- YW5zOjA= -->
> Reflexion reflects on feedback from the environment (e.g. failing tests), stores the reflection and retries with it in context. Huang et al. found that asking a model to check its own reasoning with no new information does not reliably improve answers and can degrade them, so build loops around compilers, tests, linters and evals.
> Ref: rules/06_agentic-workflows.md, Key concepts (Reflection); Biswas & Talukdar (2025) ch 4 Reflection and Introspection; Shinn et al., Reflexion; Huang et al., *Large Language Models Cannot Self-Correct Reasoning Yet*

Q: A team spawns a reviewer subagent and hands it the author agent's full transcript. Why is that review weak, and what is the fix?
- It is too slow, since the transcript is long; give it a smaller and cheaper model instead
- It is too strict, since it sees every step; give it only the final commit message to read
- It shares the author's blind spots; give it the diff and the spec, not the transcript
- It lacks the tools, since reviewers need Edit; give it write access to fix what it finds
<!-- YW5zOjI= -->
> A reviewer with the same context as the author shares its blind spots; feedback must carry new information, and a reviewer with a different context is one source of it. Give it the diff and the spec. Spawning a "review" with the same context is a listed pitfall.
> Ref: rules/06_agentic-workflows.md, Common pitfalls; Aula/class-06 deck, subagents frame; Biswas & Talukdar (2025) ch 6 Exploring the Coordinator, Worker, and Delegator Approach

## multi-agent

Q: Why should parallel agents each work in their own git worktree?
- It lets every agent share one context window, so they can read each other's reasoning
- It removes all merge conflicts, since git resolves overlapping edits from worktrees itself
- It gives every agent a different model tier, so the cheapest model handles each checkout
- Each agent gets its own checkout, so none overwrites another's edits; conflicts surface at merge
<!-- YW5zOjM= -->
> Parallel agents in one working tree overwrite each other's edits. Separate worktrees give each its own checkout; conflicts do not vanish, they move to merge time, where they are visible. Each branch then passes the full suite before merging, in dependency order.
> Ref: rules/06_agentic-workflows.md, Key concepts (Parallel and background agents) and Common pitfalls; Aula/class-06 deck, worktrees frame

Q: Four agents will build a feature that touches the API, the database schema, a worker and the UI. What should happen before they start?
- Start all four at once on main, so each agent sees the others' edits as soon as they land
- Land shared interfaces, schemas and fixtures on main, then give each agent its own files
- Give each agent the whole repository, so it can change any file that its part might need
- Let the agents agree on the interfaces among themselves while they write their own code
<!-- YW5zOjE= -->
> Decompose along module boundaries so file sets do not overlap, and land shared contracts (interfaces, types, schemas, test fixtures) on main before fan-out; agents then code against frozen contracts, and a contract change goes back through the coordinator. Overlapping file sets mean sequential work, not parallel.
> Ref: rules/06_agentic-workflows.md, Key concepts (Orchestrating several agents on a large project) and Self-check question 8; Richards & Ford, *Fundamentals of Software Architecture* ch 3 Modularity

Q: According to Anthropic's multi-agent research system post, when does an orchestrator with parallel workers pay off?
- On every task, since more workers always finish faster and spend fewer tokens in total
- On tightly coupled code edits, since workers can share files and edit them side by side
- On simple questions, since spawning many workers avoids the cost of planning the answer
- On breadth-first tasks with independent sub-questions, since it uses many more tokens
<!-- YW5zOjM= -->
> It pays on valuable, breadth-first tasks whose sub-questions are independent; it uses many more tokens than a single agent, so the task must be worth it, and effort should scale with complexity. Tightly coupled coding edits parallelize poorly.
> Ref: rules/06_agentic-workflows.md, Key concepts (Multi-agent research system); Anthropic, *How we built our multi-agent research system*

Q: Which observation is a sign that running several agents in parallel has stopped paying off?
- Most PRs hit merge conflicts, and the review queue is longer than the coding time
- Each agent finishes within its budget, and every branch passes the full test suite
- The coordinator reads only short results, and never re-reads the workers' own files
- Each agent writes its blocker into the plan file, and then stops instead of improvising
<!-- YW5zOjA= -->
> Signs it is not paying off: merge conflicts in most PRs, agents waiting on each other's interfaces, and a review queue longer than the coding time; then cut the number of parallel agents. Review throughput is the bottleneck: parallelism moves the queue, it does not shorten it. The other options describe the healthy practices the class recommends.
> Ref: rules/06_agentic-workflows.md, Key concepts (Orchestrating several agents on a large project); Aula/class-06 deck, "Pitfalls"

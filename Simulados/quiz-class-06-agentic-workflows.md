---
quiz: "Class 06 — Agentic Workflows: concepts"
tags:
  foundations: "Foundations: control flow, chain reliability and verified steps"
  plan-act-verify: "Plans, verification evidence and bounded loops"
  multi-agent: "Subagents, parallel agents and merges"
---

## foundations

Q: A workflow runs $k$ steps in sequence and succeeds iff every step succeeds; step $i$ succeeds with probability $p_i$. Which statement of the chain's reliability, with its hypothesis, is correct?
- $P=\min_i p_i$, since the weakest step decides; it needs no assumption about how the steps' failures relate
- $P=\prod_i p_i$ if steps succeed independently, so $k$ equal steps need $p\ge R^{1/k}$ to reach a target $R$
- $P=\prod_i p_i$ whatever the dependence between steps, so $k$ equal steps need $p\ge R/k$ to reach a target $R$
- $P=\frac{1}{k}\sum_i p_i$ if steps succeed independently, so adding steps of equal $p$ leaves reliability unchanged
<!-- YW5zOjE= -->
> Proposition 1: success is the intersection of the step events, and independence turns its probability into the product; $p^k\ge R\iff p\ge R^{1/k}$ (at $p=0.95$ a chain falls below one half at 14 steps). Independence is a hypothesis, not a fact about agents: an early wrong assumption makes later steps fail together, and an observed success rate well below $\prod_j\hat p_j$ is the empirical sign of it.
> Ref: rules/06_agentic-workflows.md, Key concepts (Plans as artefacts); Aula/class-06 deck, "Proposition 1: a chain is only as reliable as the product of its steps" and "Attributing failures, and testing the model of Proposition 1"; Huyen, *AI Engineering* (2025), Ch. 6 RAG and Agents (agent failure modes and evaluation)

Q: Each attempt at a step is correct with probability $p$, independently. A check never rejects a correct output and rejects a wrong one with probability $d$; a rejected attempt is retried at most $r$ times. Which statement is correct?
- With enough retries the silent-error rate goes to 0 for any $d>0$, since every wrong attempt is caught at some point
- The silent-error rate is $(1-p)^{r+1}$ for any $d$, so raising $r$ is the main lever and $d$ matters only at $r=0$
- The step is correct with probability $1-(1-p)^{r+1}$ for any $d$, since the check's detection rate cancels out
- The silent-error rate is at least $(1-p)(1-d)$ for any $r$; only at $d=1$ is the step correct with chance $1-(1-p)^{r+1}$
<!-- YW5zOjM= -->
> Proposition 2: with $x=(1-p)d$ and $S=\sum_{j=0}^{r}x^j\ge1$, the step ends silently wrong with probability $(1-p)(1-d)S\ge(1-p)(1-d)$: a wrong output the check accepts flows on, and no retry sees it. Retries convert only visible failures; raise $d$ (better tests) before raising $r$. The hypothesis "the check never rejects a correct output" is what a flaky test breaks.
> Ref: rules/06_agentic-workflows.md, Key concepts (Reflection); Aula/class-06 deck, "Proposition 2: what a verifier with retries does to a step" and "Proposition 2 in numbers: the check's detection rate is the ceiling"

Q: The course tells a workflow from an agent by who owns the control flow. This class's orchestrator reads an approved plan file, launches one headless worker per work item, runs each item's check itself and merges in plan order. How is it classified?
- As an agent, since the workers are language models and so the whole system's control flow is chosen by a model
- As a single call, since each worker is launched once, and a system with no retries is neither a workflow nor an agent
- As a workflow whose steps are agents, since code fixes fan-out, acceptance and merge order, and models act in workers
- As an agent, since a plan file a model wrote makes every later branch of the system a choice the model made at run time
<!-- YW5zOjI= -->
> Definition 1: a workflow is a graph of calls and checks whose order and branching are fixed by your code; an agent is a loop in which the model picks the next action. Agents are steps inside workflows: Python decides fan-out, acceptance and merge order, and the model owns only what happens inside a worker. The plan is approved before code fans it out, so the run-time split becomes reviewable. Pick the lowest tier that works.
> Ref: rules/06_agentic-workflows.md, Key concepts (Orchestrating several agents on a large project); Aula/class-06 deck, "Definition 1: workflow vs agent (who owns the control flow)" and "The pipeline: plan $\to$ items $\to$ worktrees $\to$ ordered merges"

## plan-act-verify

Q: When an agent writes both a tracer bullet and a prototype, how do the two differ?
- The tracer bullet is thin, end to end and kept; the prototype is thrown away after one risk
- The tracer bullet is throwaway and tests one risk; the prototype is the product's first core
- Both are kept and merged, since agents make code so cheap that nothing needs to be deleted
- Both are thrown away, since only the final implementation should ever reach the main branch
<!-- YW5zOjA= -->
> A tracer bullet proves the architecture end to end and grows by small verified increments; a prototype is throwaway and explores one risk. With agents prototypes are nearly free, so the discipline is to label them, learn and delete them, never letting a prototype become the product by accident.
> Ref: rules/06_agentic-workflows.md, Key concepts (Tracer bullets vs prototypes); Aula/class-06 deck, "Tracer bullets, prototypes and verification"; Hunt & Thomas, *The Pragmatic Programmer* ch 2 §10 Tracer Bullets, §11 Prototypes and Post-it Notes

Q: An agent reports "done, all tests pass." What counts as verification before this work merges?
- The agent's report, since a capable model would not claim success it had not achieved
- The command and its test output, re-run yourself on anything that is going to merge
- A second prompt asking the same agent to double-check its work and confirm the claim
- The size of the diff, since a short change is unlikely to break any existing tests
<!-- YW5zOjE= -->
> Verification is evidence you can re-run: test output, type checker, build, a screenshot, a benchmark. The agent saying "done" or "all tests pass" without the output is not evidence; asking it to double-check adds no new information. In the orchestrator the acceptance check belongs to the coordinator, never to the worker.
> Ref: rules/06_agentic-workflows.md, Common pitfalls; Aula/class-06 deck, "Tracer bullets, prototypes and verification" and "Misconceptions (2/2): about checks and control flow"

Q: An evaluator–optimizer loop generates a candidate, evaluates it, and stops on a pass or after $N$ rounds. Each round passes independently with probability $q>0$. Which statement is correct?
- The loop passes with probability $Nq$ and takes $N$ rounds on average, since every round runs whatever came first
- The loop passes with probability $1-q^N$ and takes $1/q$ rounds on average, since the first pass is geometric
- The loop passes with probability $(1-q)^N$ and takes $N/2$ rounds on average, since a pass is as likely anywhere
- The loop passes with probability $1-(1-q)^N$ and takes $(1-(1-q)^N)/q\le\min(N,1/q)$ rounds on average
<!-- YW5zOjM= -->
> Proposition 7: the first passing round $G$ is geometric with parameter $q$, rounds $=\min(G,N)$, and $P(G>N)=(1-q)^N$; summing $P(G>j)$ for $j<N$ gives the mean. The cap $N$ makes termination certain and also caps cost, since every round is a model call plus an evaluation. Independence is the weak spot: feedback can raise $q$ on later rounds, and a shared misunderstanding lowers it.
> Ref: rules/06_agentic-workflows.md, Key concepts (Reflection) and Common pitfalls; Aula/class-06 deck, "Proposition 7: an evaluator--optimizer loop under a cap" and "Patterns 4--5: orchestrator--workers and evaluator--optimizer"

## multi-agent

Q: A change needs $C$ minutes to land shared contracts, then $W$ minutes of work split into $k$ equal items run in parallel, then $k$ serial merges of $m$ minutes each, with no conflicts. Which statement about the number of agents is correct?
- Total time is $C+W/k$, falling in $k$, so the best plan runs as many agents as there are files to edit
- Total time is $C+W/k+m$, so merges add a constant and the best plan still runs as many agents as it can
- Total time is $C+W/k+mk$, minimised at $k^*=\sqrt{W/m}$, so cheaper merges buy more than extra agents
- Total time is $C+W+mk$, as parallel work cannot shorten $W$, so the best plan is a single agent, $k=1$
<!-- YW5zOjI= -->
> Proposition 4: the parallel phase takes the longest item, $W/k$ (Proposition 3: wall time is the max, cost is the sum), and merges add $mk$; $T'(k)=0$ at $k^\ast=\sqrt{W/m}$ with $T(k^\ast)=C+2\sqrt{Wm}$. List L06's data ($C=20$, $W=180$, $m=10$) give four agents, and eight are slower than four. Unequal items only make $T$ larger.
> Ref: rules/06_agentic-workflows.md, Key concepts (Orchestrating several agents on a large project); Aula/class-06 deck, "Proposition 4: how many agents? Merges set the optimum" and "Worked example 2: steps, answer, interpretation"

Q: Parallel workers each change only paths inside their own scope $O_i$, and the scopes are pairwise disjoint ($O_i\cap O_j=\varnothing$ for $i\ne j$). Which statement about merging their branches is correct?
- No conflict of any kind can arise, since disjoint scopes mean the items cannot depend on each other at run time
- No textual conflict can arise, but items can still break each other through shared meaning, timing or identity
- Textual conflicts still arise at a rate that grows with $k$, since git merges whole commits, not paths one by one
- Textual conflicts vanish only if each worker also has its own worktree, since disjoint scopes alone cannot stop them
<!-- YW5zOjE= -->
> Proposition 5(b): git's three-way merge works path by path, and a textual conflict needs the same path changed on both sides, which disjoint scopes rule out. It says nothing about connascence of meaning, algorithm, timing or identity, which is why contracts are frozen before fan-out and the full suite runs after each merge. A worktree isolates files on disk, not work: scope isolation comes from the acceptance check (diff $\subseteq O_i$).
> Ref: rules/06_agentic-workflows.md, Key concepts (Orchestrating several agents on a large project); Aula/class-06 deck, "Proposition 5: proof" and "Definition 5: isolation --- workspace, scope, tools"; Richards & Ford, *Fundamentals of Software Architecture* ch 3 Modularity

Q: A team spawns a reviewer subagent and hands it the author agent's full transcript. Why is that review weak, and what is the fix?
- It is too slow, since the transcript is long; give it a smaller and cheaper model instead
- It is too strict, since it sees every step; give it only the final commit message to read
- It shares the author's blind spots; give it the diff and the spec, not the transcript
- It lacks the tools, since reviewers need Edit; give it write access to fix what it finds
<!-- YW5zOjI= -->
> A reviewer with the same context as the author shares its blind spots; feedback must carry new information, and a reviewer with a different context is one source of it. Give it the diff and the spec. A reviewer keeps a read-only tool whitelist, which is stronger than any instruction.
> Ref: rules/06_agentic-workflows.md, Common pitfalls; Aula/class-06 deck, "Subagent roles: planner, implementer, reviewer, scout" and "A reviewer subagent (definition file)"; Biswas & Talukdar (2025) ch 6 Exploring the Coordinator, Worker, and Delegator Approach

Q: Which observation is a sign that running several agents in parallel has stopped paying off?
- Most PRs hit merge conflicts, and the review queue is longer than the coding time
- Each agent finishes within its budget, and every branch passes the full test suite
- The coordinator reads only short results, and never re-reads the workers' own files
- Each agent writes its blocker into the plan file, and then stops instead of improvising
<!-- YW5zOjA= -->
> Signs it is not paying off: merge conflicts in most PRs, agents waiting on each other's interfaces, and a review queue longer than the coding time; then cut the number of parallel agents. Review throughput is the bottleneck: parallelism moves the queue, it does not shorten it. The other options describe the healthy practices the class recommends.
> Ref: rules/06_agentic-workflows.md, Key concepts (Orchestrating several agents on a large project); Aula/class-06 deck, "Orchestrating a large project (3/3): coordinator, merges, budgets" and "Pitfalls"

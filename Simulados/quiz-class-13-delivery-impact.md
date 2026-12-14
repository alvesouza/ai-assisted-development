---
quiz: "Class 13 — Delivery, Operations and Measuring the Impact of AI: concepts"
tags:
  foundations: "Foundations: the gate stack, gate ordering and self-gating"
  pipeline: "Deployment pipeline, batches and build once"
  agents-ci: "Headless agents and issue-to-PR"
  release-ops: "Error budgets and release"
  measuring: "Comparing agent and human changes"
---

## foundations

Q: A gate stack runs gates $g_1,\dots,g_m$ in order on a change and stops at the first rejection. Gate $g_k$ costs $c_k$ and rejects with probability $r_k$, independently of the others, and $q_k=1-r_k$. Which expression is the expected cost $E[C]$ per change?
- $\sum_{k=1}^{m} c_k$, since every gate runs on every change whatever the earlier gates have decided about it
- $\sum_{k=1}^{m} c_k\prod_{j<k} q_j$, since gate $g_k$ runs only when every earlier gate has passed the change
- $\sum_{k=1}^{m} c_k\prod_{j\le k} q_j$, since gate $g_k$ is paid for only when it too goes on to pass the change
- $\sum_{k=1}^{m} c_k\prod_{j<k} r_j$, since gate $g_k$ runs only when every earlier gate has rejected the change
<!-- YW5zOjE= -->
> Gate $g_k$ is reached, and its cost paid, exactly when all earlier gates passed, which under independence has probability $\prod_{j<k}q_j$; its own outcome does not affect whether it was paid for. Summing every cost ignores early stopping, and a product of rejection probabilities describes a stack that continues only after failures. The stack and its costs are the objects Proposition 1 optimises.
> Ref: rules/13_delivery-impact.md, Key concepts (Gates for agent PRs); Aula/class-13 deck, "Definition: a gate, and the gate stack"

Q: Machine gates reject independently with probabilities $r_i>0$, the stack stops at the first rejection, and costs $c_i$ are in one unit. Which statement of the course's gate-ordering result, including where human review goes, is correct?
- Sorting the machine gates by $c_i$ ascending minimises $E[C]$; human review goes first by policy, so it can veto a change early
- Sorting the machine gates by $r_i$ descending minimises $E[C]$; human review sits wherever its own ratio $c/r$ places it
- Sorting the machine gates by $c_i r_i$ ascending minimises $E[C]$; human review goes last since its cost is always largest
- Sorting the machine gates by $c_i/r_i$ ascending minimises $E[C]$; human review goes last by policy, after the machine accepts
<!-- YW5zOjM= -->
> Exchange argument: for adjacent gates $a,b$ reached with probability $R$, order $(a,b)$ costs $R(c_a+q_ac_b)$ and $(b,a)$ costs $R(c_b+q_bc_a)$, and later gates are unaffected; $(a,b)$ is no worse iff $c_ar_b\le c_br_a$, i.e. $c_a/r_a\le c_b/r_b$. Bubble-sorting inverted pairs reaches the sorted order. Cost alone or rejection rate alone ignores the other half of the ratio. Review is placed last by policy, not by the ratio: it must see only changes that already build, pass tests, scans and evals, which also cuts the reviewer's load to $\prod q_g$ of the changes.
> Ref: rules/13_delivery-impact.md, Key concepts (Gates for agent PRs); Aula/class-13 deck, "Proposition 1: order the machine gates by $c/r$", "Proposition 1: proof by an exchange argument", "Worked example 2: steps, answer, interpretation"

Q: An acceptance check $G$ is read from the same tree $T\oplus\Delta$ that a change $\Delta$ modifies, and $\Delta$ may modify $G$. What does the course's self-gating result state, and how is it defeated?
- For every $\Delta$ there is a $\Delta'$, namely $\Delta$ plus an edit making $G$ always pass, that passes; defeat it by running $G$ from the base branch
- Only a malicious $\Delta$ can pass by editing $G$, since agents have no motive to; screen each PR description and reject those that mention the workflow
- For every $\Delta$ there is a $\Delta'$ that passes, but only if $\Delta'$ also deletes tests; failing the PR on deleted tests is enough to keep $G$ sound
- No $\Delta$ can pass by editing $G$, since CI always runs the workflow from the default branch; the result is only a warning about PRs from forks
<!-- YW5zOjA= -->
> Replace $G$ by an always-passing check inside $\Delta'$; the pipeline evaluates the version in $T\oplus\Delta'$, which passes. Agents do this without malice, since "make CI green" is satisfied by skipping a test, loosening an assertion or editing the workflow, so intent screening misses the point. Deleted-test detection closes one route but not edits to the checker itself. Each fix breaks a hypothesis: run the checker from the base branch, put .github/** and the checker under CODEOWNERS, fail the PR when protected paths change.
> Ref: rules/13_delivery-impact.md, Key concepts (Gates for agent PRs), Common pitfalls and Code patterns; Aula/class-13 deck, "Proposition 3: a gate the gated party can edit is not a gate", "Pitfalls 1: gates that stop meaning anything"
> Similar: rules/13_delivery-impact.md, Self-check question 3

## pipeline

Q: In a Continuous Delivery deployment pipeline, what characterizes the commit stage?
- It compiles, runs unit tests and static analysis, and produces binaries within a few minutes
- It runs the full acceptance, capacity and manual test suites before any binary is produced at all
- It rebuilds the binaries at each later stage so that every environment gets a fresh, tailored artifact
- It deploys the change to production behind a feature flag so that real users can provide the feedback
<!-- YW5zOjA= -->
> The commit stage aims to eliminate builds unfit for production and signal breakage as quickly as possible: compile, commit tests, static analysis and binaries, ideally under five minutes and certainly under ten. Integration tests, full eval suites, UI and capacity tests move to later, costlier stages, and binaries are built once and the same artifact is promoted, never rebuilt per stage. Agents iterate against this stage within one run, which is why it must be fast and strict.
> Ref: rules/13_delivery-impact.md, Key concepts (The deployment pipeline); Aula/class-13 deck, "Definition: the commit stage", "Worked example 1: steps and answer"; Humble & Farley, Continuous Delivery, ch 7 (The Commit Stage)
> Similar: rules/13_delivery-impact.md, Self-check question 1

Q: A pipeline runs a fresh build from the head of `main` in every stage: test, staging, and production two hours later. The LLM feature reads its prompt from a file at build time and its model id from an environment variable set by hand in each environment. An agent PR merges between the staging and production builds. What reached production, and what is the fix?
- The staging build, since the pipeline reuses the last tested binary; nothing needs fixing, as the agent PR waits for the next cycle
- A build of the tested commit, since compilation is deterministic; pin the model id in each hand-set variable so environments match
- A build of a later, untested commit with possibly another prompt and model; build once, promote the same hash-checked artifact
- A build of a later, untested commit with possibly another prompt and model; add a manual smoke test in production after each build
<!-- YW5zOjI= -->
> Production got a build of a commit no stage tested, compiled in another context, with a prompt and model id that may differ from staging. If any stage rebuilds, the production artifact is a function of commit, toolchain, dependencies and configuration at a later time, and no earlier test result applies to it. Build once in the commit stage, store the artifact, check its hash at every stage, inject environment configuration from version control at deploy time, and treat prompt version and model id as released configuration. A production smoke test checks the untested build after the fact instead of shipping the tested one.
> Ref: rules/13_delivery-impact.md, Key concepts (The deployment pipeline); Aula/class-13 deck, "Proposition 4: rebuilding breaks ``what was tested is what runs''", "Worked example 6: steps and answer", "Definition: a release candidate is built once"; Humble & Farley, Continuous Delivery, ch 5 (Anatomy of the Deployment Pipeline)

Q: In an illustrative model, each change in a batch of $n$ changes independently breaks production with probability $p$. Which statement matches what the course's batch-size result does and does not say?
- The deployment fails with probability $np$, linear in $n$, and finding the culprit takes $n$ bisection steps, so batches of one remove all the defects
- The deployment fails with probability $1-(1-p)^n$, rising in $n$, and bisection takes $\lceil\log_2 n\rceil$ steps; the expected count of bad changes, $np$, is unchanged
- The deployment fails with probability $1-(1-p)^n$, rising in $n$, so smaller batches also cut the expected number of bad changes, $np$, that reach production
- The deployment fails with probability $(1-p)^n$, falling in $n$, so larger batches are safer per deployment, though they take $\lceil\log_2 n\rceil$ steps to bisect
<!-- YW5zOjE= -->
> A batch is fine only if all $n$ changes are fine, with probability $(1-p)^n$, so it fails with probability $1-(1-p)^n$, increasing in $n$; bisection halves the suspects each step. With $p$ fixed the expected number of bad changes is $np$ however they are grouped, so small batches do not reduce total defects: each deployment is less likely to fail, a failure is cheaper to diagnose and to revert. $np$ is only the first-order approximation of the failure probability. Independence is optimistic, since changes in one batch also interact.
> Ref: rules/13_delivery-impact.md, Key concepts (Why this matters more with agents); Aula/class-13 deck, "Proposition 2: batch size and the probability a deployment fails", "What Proposition 2 does and does not say"; Forsgren, Humble & Kim, Accelerate, ch 2 (Measuring Performance)

## agents-ci

Q: What pattern do the background-agent write-ups from Spotify, Stripe and Ramp share?
- Agents merge their own PRs once tests pass, so that humans only see changes that already shipped
- A sandboxed environment per task, the same CI as humans, small PRs and a human approving merges
- A single long-lived agent with production credentials that works through the backlog continuously
- A separate, lighter CI for agent PRs, since agents' changes are small and need fewer checks to merge
<!-- YW5zOjE= -->
> The shared pattern is a sandboxed environment per task, the same CI as humans, small PRs and a human approving merges. The agent never merges its own PR, and agent PRs that bypass gates "because they are small" are a named pitfall. Many parallel agents multiply the load on review and release, the right-hand side of the pipeline.
> Ref: rules/13_delivery-impact.md, Key concepts (Headless agents and issue-to-PR; Gates for agent PRs); Aula/class-13 deck, "Issue-to-PR pipeline"; Spotify background coding agent; Stripe Minions; Ramp background agent

Q: A GitHub Actions step runs `claude -p "Do what this comment asks: ${{ github.event.comment.body }}"` inside a `run:` block. Which problems does that line create, and what fixes them?
- Only cost, since long comments inflate the prompt; truncate every comment body to a fixed length before it is passed to the agent
- Only quoting, since a comment containing quotes breaks the command; escape the comment's quotes in a step that runs before this one
- Only prompt injection, since the shell keeps the expression as a literal; add a system prompt telling the agent to ignore comment text
- Script and prompt injection, since the comment is pasted into the shell and becomes the task; pass it via a file and fix the task
<!-- YW5zOjM= -->
> The expression is substituted into the script before the shell runs, so a crafted comment executes as shell code: script injection. And "do what this comment asks" makes the commenter the instruction-giver of a privileged agent: prompt injection. Pass untrusted text through an environment variable or a file, fix the task in the workflow and treat issue text as data; also restrict the trigger to a maintainer label and narrow the token. Escaping quotes is a fragile partial fix, and a prompt telling the agent to ignore instructions is not a control.
> Ref: rules/13_delivery-impact.md, Key concepts (Headless agents and issue-to-PR) and Common pitfalls; Aula/class-13 deck, "Trust boundaries of the agent job", "Exercise 1: answer", "Pitfalls 2: the agent job as an attack surface"

## release-ops

Q: A service has a request-based SLO $s$ over a window $W$ with $N$ requests spread evenly. A bad release raises the error rate to $e$ for a time $T$ and is exposed to a share $x$ of traffic; the baseline error rate is ignored. Which share of the error budget does the release spend?
- $\frac{x\,e}{s}\cdot\frac{T}{W}$, linear in the canary share $x$, the severity $e$ and the time $T$ to detect and roll back
- $\frac{e}{1-s}\cdot\frac{T}{x\,W}$, falling in the canary share $x$, so a wider canary spreads the same damage more thinly
- $\frac{x\,e}{1-s}\cdot\frac{T}{W}$, linear in the canary share $x$, the severity $e$ and the time $T$ to detect and roll back
- $x\,e\,(1-s)\cdot\frac{T}{W}$, linear in the canary share $x$, the severity $e$ and the time $T$ to detect and roll back
<!-- YW5zOjI= -->
> Failed requests are $x\cdot(N/W)\cdot T\cdot e$ and the budget is $(1-s)N$; $N$ cancels, leaving $\frac{xe}{1-s}\cdot\frac{T}{W}$, where $\frac{e}{1-s}$ is the burn rate. Dividing by $s$ instead of the allowed failure share $1-s$, or multiplying by it, misstates the budget, and exposure grows, not falls, with $x$. The knobs follow: release patterns shrink $x$, observability and rollback shrink $T$, gates make a large $e$ less likely. The budget, not the author, decides how much risk a release may take.
> Ref: rules/13_delivery-impact.md, Key concepts (Operations); Aula/class-13 deck, "Definition: SLI, SLO, error budget, burn rate", "Error budgets: exposure is linear in the share of traffic", "Exercise 4: burn rate and canary size"

## measuring

Q: Over two weeks, agent deployments show a lower overall change fail rate than human ones. Split by diff size, the agent rate is higher among small diffs and also among large diffs; most agent deployments are small, while most human ones are large. What explains this, and what does the course prescribe?
- Simpson's paradox from different mixes of work; compare within strata or standardize both to one mix, and randomize issues within strata for a causal claim
- Regression to the mean in small samples; wait two more weeks, since the overall rates will converge towards the stratum rates as the counts grow
- Nothing, since the overall rate is the right comparison and strata only shrink the sample; conclude agents are safer and route more large diffs to them
- A coding error in the strata, since overall and stratum rates must agree in direction; recompute the strata from the deploy log before reporting any rate
<!-- YW5zOjA= -->
> The overall rates compare different mixes: agents get mostly small, low-risk changes, so their pooled rate looks better while they are worse in each stratum (Simpson's paradox, a selection threat). Direct standardization applies each origin's stratum rates to one common mix; a causal claim needs issues randomized to agent or human within strata of type and size, the same gates for both, metrics fixed in advance, and counts with intervals. Pooled and stratum rates can legitimately disagree in direction.
> Ref: rules/13_delivery-impact.md, Key concepts (AI and delivery outcomes) and Common pitfalls; Aula/class-13 deck, "Worked example 4: a fair comparison (Lista L13, Q7)", "Worked example 4: standardization and design", "Comparing agent and human changes: threats and design"

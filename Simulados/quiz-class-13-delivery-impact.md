---
quiz: "Class 13 — Delivery, Operations and Measuring the Impact of AI: concepts"
tags:
  pipeline: "Deployment pipeline and gates"
  agents-ci: "Headless agents and issue-to-PR"
  release-ops: "Release and incident response"
  measuring: "DORA metrics and evidence on AI"
---

## pipeline

Q: In a Continuous Delivery deployment pipeline, what characterizes the commit stage?
- It compiles, runs unit tests and static analysis, and produces binaries within a few minutes
- It runs the full acceptance, capacity and manual test suites before any binary is produced at all
- It rebuilds the binaries at each later stage so that every environment gets a fresh, tailored artifact
- It deploys the change to production behind a feature flag so that real users can provide the feedback
<!-- YW5zOjA= -->
> The commit stage gives fast feedback: compile, unit tests, static analysis and binaries in minutes, so agents and people can iterate on it. Acceptance, capacity and manual tests come in later, costlier stages, and binaries are built once and the same artifact is promoted, never rebuilt per stage.
> Ref: rules/13_delivery-impact.md, Key concepts (The deployment pipeline); Humble & Farley, Continuous Delivery, ch 7 (The Commit Stage)
> Similar: rules/13_delivery-impact.md, Self-check question 1

Q: Why does the course treat the CI pipeline as more important once agents write much of the code?
- Agents write code that fails compilation far more often than human code, so builds break more often
- Agents cannot run tests themselves, so CI is the only place where their changes are ever executed
- Agents raise the number and size of changes, and a check missing from CI will eventually be violated
- Agents need CI logs as training data, so a richer pipeline lets them learn the team's conventions
<!-- YW5zOjI= -->
> Agents increase the number and size of changes, and the pipeline is the one reviewer that never gets tired: if a check is not in CI, assume generated code will eventually violate it. Large batches also raise risk, so diff size per agent PR should be limited. Agents can run tests; the point is that CI is the arbiter they cannot skip.
> Ref: rules/13_delivery-impact.md, Key concepts (Why this matters more with agents); Humble & Farley, Continuous Delivery, ch 5 (Anatomy of the Deployment Pipeline)

Q: An agent's pull request modifies the CI workflow file that gates that same pull request. Why is this a pitfall?
- Workflow files are written in YAML, which agents tend to format inconsistently and break by accident
- Workflow changes slow the pipeline, since every edit invalidates the cached build of the commit stage
- Workflow edits belong to a separate repository, so the PR would fail to merge for technical reasons
- A gate that the gated change can rewrite stops being a gate, so such paths need human review instead
<!-- YW5zOjM= -->
> A pipeline that agents can modify in the same PR they are gated by is a named pitfall: the change could weaken or remove its own checks. Size and scope gates therefore forbid paths such as .github/** or route them to a human. The concern is the integrity of the gate, not YAML formatting.
> Ref: rules/13_delivery-impact.md, Key concepts (Gates for agent PRs), Common pitfalls and Code patterns
> Similar: rules/13_delivery-impact.md, Self-check question 3

## agents-ci

Q: What pattern do the background-agent write-ups from Spotify, Stripe and Ramp share?
- Agents merge their own PRs once tests pass, so that humans only see changes that already shipped
- A sandboxed environment per task, the same CI as humans, small PRs and a human approving merges
- A single long-lived agent with production credentials that works through the backlog continuously
- A separate, lighter CI for agent PRs, since agents' changes are small and need fewer checks to merge
<!-- YW5zOjE= -->
> The shared pattern is a sandboxed environment per task, the same CI as humans, small PRs and a human approving merges. The agent never merges its own PR, and agent PRs that bypass gates "because they are small" are a named pitfall.
> Ref: rules/13_delivery-impact.md, Key concepts (Headless agents and issue-to-PR; Gates for agent PRs); Spotify background coding agent; Stripe Minions; Ramp background agent

Q: An issue-to-PR workflow lets anyone trigger the coding agent by commenting on an issue. What is the main risk, and the fix?
- Issue text is attacker-controlled input to a privileged agent; restrict triggers and narrow the token
- Too many runs exhaust the CI minutes budget; batch all comments into one nightly agent run instead
- Comments are too short to specify a task; require a full design document before the agent runs
- Duplicate PRs pile up for the same issue; let the agent close older PRs automatically when it starts
<!-- YW5zOjA= -->
> Issue and PR text are attacker-controlled input to an agent that holds a write token, so this is prompt injection with real permissions. Restrict who can trigger the agent, for example a maintainer-applied label, and give its token the narrowest permissions, with no long-lived write tokens or production secrets in the job.
> Ref: rules/13_delivery-impact.md, Key concepts (Headless agents and issue-to-PR) and Common pitfalls; deck class-13, "Headless agents in CI"

## release-ops

Q: What does separating deployment from release mean, and why does it matter for agent-written changes?
- Deploying only on weekends and releasing on weekdays, so that agent changes get a quiet trial period
- Deploying agent changes to staging only and releasing human changes to production, so risk stays low
- Shipping code dark and turning it on with a flag, so a bad change can be switched off without a deploy
- Deploying all pending changes as one large release, so that a single rollback undoes every agent change
<!-- YW5zOjI= -->
> Separating deployment from release (feature flags, canary, blue-green) makes rollback cheap: the code is in production but switched off until released, and can be switched off again without a deploy. The cheaper it is to undo a change, the less you depend on catching every defect in review. Bundling changes into one large release is the large-batch risk the course warns against.
> Ref: rules/13_delivery-impact.md, Key concepts (The deployment pipeline); Humble & Farley, Continuous Delivery, ch 10 (Deploying and Releasing Applications)

Q: What may an incident-triage agent do on its own, according to the course?
- Apply any fix it proposes directly in production, since speed of recovery matters most in an incident
- Run write commands in production when its confidence is high, and report afterwards to the on-call human
- Roll back any deployment it suspects, since rollbacks are always safe and need no approval at any time
- Read alerts, traces and recent deploys and propose a cause; actions need a human or a pre-approved step
<!-- YW5zOjM= -->
> Agents can triage with read-only access: summarize alerts, correlate deploys with error spikes, read traces and draft a runbook step. Remediation needs a human or a pre-approved, reversible action. Letting an incident agent run write commands in production is a named pitfall, whatever its confidence.
> Ref: rules/13_delivery-impact.md, Key concepts (Operations) and Common pitfalls; Google SRE book
> Similar: rules/13_delivery-impact.md, Self-check question 7

## measuring

Q: Which grouping of DORA delivery metrics is correct?
- Deployment frequency and lead time for changes measure throughput; change failure rate measures stability
- Change failure rate and lead time for changes measure throughput; deployment frequency measures stability
- Lines of code per deploy and deployment frequency measure throughput; review rounds measure stability
- Lead time for changes measures stability; deployment frequency and change failure rate measure throughput
<!-- YW5zOjA= -->
> In Accelerate, throughput is deployment frequency and lead time for changes (commit to production), and stability includes change failure rate. Accelerate also found that throughput and stability move together in high performers rather than trading off. Lines of code are an output measure, not a DORA metric.
> Ref: rules/13_delivery-impact.md, Key concepts (DORA metrics); Forsgren, Humble & Kim, Accelerate, ch 2 (Measuring Performance)
> Similar: rules/13_delivery-impact.md, Self-check question 4

Q: A manager proposes the share of code written by AI as the success metric for an agent rollout. What does the course say about this metric?
- It is a good outcome measure, since more AI-written code directly means the team delivers more value
- It is an output measure that agents inflate easily; measure lead time, failure rate and rework instead
- It is acceptable if paired with PR count, since together they capture both volume and team throughput
- It is a stability measure, so it should be balanced against deployment frequency to avoid trade-offs
<!-- YW5zOjE= -->
> Lines of code or "% of code written by AI" are output measures, not outcomes, and agents can inflate them at will; by Goodhart's law a measure that becomes a target stops measuring. Treat "AI made us faster" as a hypothesis tested with lead time, change failure rate and rework. PR count is another output measure on the course's do-not-optimise list.
> Ref: rules/13_delivery-impact.md, Learning goals, Key concepts (AI and delivery outcomes) and Common pitfalls
> Similar: rules/13_delivery-impact.md, Self-check question 5

Q: How does the DORA 2025 report frame the effect of AI on software delivery?
- As a uniform accelerator that raises throughput by a similar amount in every organization that adopts it
- As a net negative, since every team studied delivered more slowly and less stably after adopting AI
- As an amplifier of the existing system, so teams with small batches, strong tests and platforms gain most
- As neutral, since the report found no measurable association between AI adoption and delivery metrics
<!-- YW5zOjI= -->
> DORA 2025 frames AI as an amplifier, magnifying an organization's existing strengths and weaknesses: teams with strong platforms, small batches and good testing benefit more. Negative associations were reported in DORA 2024 and slower measured times in the METR RCT, but neither supports "every team got worse"; survey associations are not causal.
> Ref: rules/13_delivery-impact.md, Key concepts (AI and delivery outcomes); DORA, State of AI-assisted Software Development 2025

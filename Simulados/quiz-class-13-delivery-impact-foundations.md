---
quiz: "Class 13 — Delivery, Operations and Measuring the Impact of AI: foundations"
tags:
  foundations: "Foundations: the problem, what solved means, and how we know"
  formal-setup: "Formal definition of the problem"
  conditions: "Correctness and acceptance conditions"
  assumptions: "Working assumptions and what each one buys"
  formal-results: "How results are stated formally"
  empirics: "How results are measured and tested"
---

## foundations

Q: The course distinguishes output measures from outcome measures of AI-assisted delivery. Which pairing is correct, and which one should a team optimise?
- Lines generated is an output and delivery performance the outcome; optimise lead time, failure and recovery
- Lines of AI-generated code is the outcome and lead time is an output; optimise the share of code written by AI
- PR count and suggestion acceptance are outcomes; optimise them, since both rise when the agents are productive
- Review time is the outcome and deployment frequency an output; optimise review time by skipping human review
<!-- YW5zOjA= -->
> Lines generated, AI share, acceptance rate and PR count are outputs, easy to inflate with agents. Delivery performance, measured by DORA's throughput and instability metrics, is the outcome. Goodhart's law: a measure that becomes a target stops measuring.
> Ref: rules/13_delivery-impact.md, Key concepts (DORA metrics) and Common pitfalls; Aula/class-13 deck, "Definition: output vs outcome measures", "Exercise 3: ``70\% of our code is written by AI'' (Lista L13, Q9)"

Q: The course calls the deployment pipeline the one reviewer that never gets tired. What does that imply about where a property of agent-written code must be enforced?
- In the agent's system prompt, since a model told about a rule follows it reliably across every pull request
- In the human review only, since reviewers read every line and so catch what an automated pipeline misses
- In the incident process, since production failures reveal which properties matter enough to be checked
- In CI, since a check not in the pipeline should be assumed to be violated eventually by generated code
<!-- YW5zOjM= -->
> Agents raise the number and size of changes; every change goes through the same automated path. If a property matters, a gate must fail on it; prompt rules are not build rules. Human review is scaled by risk and is the last gate, not the only one.
> Ref: rules/13_delivery-impact.md, Key concepts (Why this matters more with agents); Aula/class-13 deck, "More changes arrive; the path to production did not get wider", "A deployment pipeline with AI-specific gates"

## formal-setup

Q: How does Continuous Delivery define the deployment pipeline that every agent PR must pass?
- A set of optional checks each author runs locally, with the binary rebuilt for each environment it reaches
- A manual release checklist run weekly, where a release manager rebuilds and approves each artifact by hand
- A staging server where agents deploy directly, with the pipeline consulted only for human-authored changes
- An automated path from commit to release that every change triggers, with binaries built once and promoted
<!-- YW5zOjM= -->
> Every change triggers the pipeline; each stage gives more confidence at more cost. The commit stage compiles, runs unit tests and static analysis in minutes; later stages run acceptance and other tests; the same artifact is built once and promoted. Rebuilding per environment means you test a different binary from the one you ship.
> Ref: rules/13_delivery-impact.md, Key concepts (The deployment pipeline); Aula/class-13 deck, "Definition: the deployment pipeline", "Definition: a release candidate is built once"; Humble & Farley, Continuous Delivery, ch 5 (Anatomy of the Deployment Pipeline)

Q: Which grouping of DORA's current five delivery metrics is correct?
- Throughput: change fail rate and rework rate; instability: lead time, deployment frequency and recovery time
- Throughput: lead time, deploy frequency, recovery time; instability: change fail rate and rework rate
- Throughput: lines of code, PR count and lead time; instability: change fail rate and the revert rate of PRs
- Throughput: deployment frequency only; instability: lead time, recovery time, fail rate and the rework rate
<!-- YW5zOjE= -->
> DORA's current guide lists change lead time, deployment frequency and failed deployment recovery time as throughput, and change fail rate and deployment rework rate as instability. Accelerate's original four were deployment frequency, lead time, change failure rate and time to restore. Lines of code is not a DORA metric.
> Ref: rules/13_delivery-impact.md, Key concepts (DORA metrics); Aula/class-13 deck, "DORA's current metric set", "Definition: the four key measures (Accelerate ch 2)"

## conditions

Q: Which condition does the course set for an agent PR's tests before it may reach human review?
- CI must fail if a test is removed, skipped or loosened, and flaky tests must not be retried into green
- Tests must pass after any number of retries, since flaky failures are noise and a later green run settles it
- The agent may edit failing tests to match its change, provided the PR description explains the reason
- Tests must cover every changed line, since full coverage is the only condition the commit stage checks
<!-- YW5zOjA= -->
> The CD practice "do not comment out failing tests" becomes a changed-test detection gate. Retrying flaky tests into green makes the gate meaningless, and letting the agent loosen tests lets it pass by changing the oracle. Coverage is not the acceptance condition.
> Ref: rules/13_delivery-impact.md, Key concepts (Gates for agent PRs) and Common pitfalls; Aula/class-13 deck, "Continuous integration discipline, applied to agents", "What should break the commit stage?", "Pitfalls 1: gates that stop meaning anything"

Q: In the issue-to-PR pipeline, which condition must hold on who merges and who can trigger the agent?
- The agent merges its own PR once CI is green, and anyone who can open an issue may trigger it with a label
- The agent merges small PRs on its own, and only large PRs need a human, since size is the main risk signal
- A human approves every merge, and only trusted users may trigger the agent, whose token is narrowly scoped
- A second agent approves the merge, and the trigger is open to all, since the CI runner is already a sandbox
<!-- YW5zOjI= -->
> The agent never merges its own PR. Issue and PR text are attacker-controlled input to a privileged agent, so restrict who can trigger it, give its token the narrowest permissions, and keep production secrets out of the job. Bypassing gates because a PR is small is a listed pitfall.
> Ref: rules/13_delivery-impact.md, Key concepts (Gates for agent PRs; Headless agents) and Common pitfalls; Aula/class-13 deck, "Definition: a headless agent run and its authorization", "Issue-to-PR pipeline", "Pitfalls 2: the agent job as an attack surface"

## assumptions

Q: The course says that the cheaper it is to undo a change, the less you depend on catching every defect in review. Which practices make that assumption hold?
- Large batched releases, since fewer deployments mean fewer chances for a defect to reach any user at all
- Manual approvals for every deployment, since a human sign-off makes it unnecessary to roll back at any point
- Feature flags, canaries, blue-green switching and backward-compatible migrations, with rehearsed rollback
- Longer test suites in the commit stage, since more tests remove the need for any undo path in production
<!-- YW5zOjI= -->
> Separating deploy from release and rehearsing rollback make failures cheap to reverse; schema migrations must be expand, migrate, contract. Large batches do the opposite: harder to review, riskier to deploy, harder to revert. LLM prompt or model changes are released as flags or canaries too.
> Ref: rules/13_delivery-impact.md, Key concepts (The deployment pipeline, Release); Aula/class-13 deck, "Deploying vs releasing (Continuous Delivery ch 10)", "Expand, migrate, contract: schema changes you can roll back"; Humble & Farley, Continuous Delivery, ch 10 (Deploying and Releasing Applications)

Q: Agents may help with incident triage. Which assumption about their access keeps that safe, and what breaks without it?
- Read-only access, fixes by a human or reversible runbook steps; without it, an agent can worsen an incident
- Full production write access, since a faster fix outweighs any risk; without it, recovery time always rises
- No access to logs or traces, since telemetry may contain secrets; without it, the agent's triage is invalid
- Access only to the source repo, since production data is irrelevant to triage; without it, nothing breaks
<!-- YW5zOjA= -->
> Agents summarize alerts, correlate spikes with deploys and read traces, all read-only. Remediation needs a human or a pre-approved, reversible runbook step such as restart, roll back or scale up. Auto-remediation with write access and no approval is a listed pitfall.
> Ref: rules/13_delivery-impact.md, Key concepts (Operations); Aula/class-13 deck, "Observability and AI-assisted incident response", "Three classes of action for an incident agent", "Exercise 2: answer"; Huyen, *AI Engineering* (2025), Ch. 10 AI Engineering Architecture and User Feedback (monitoring and observability)

## formal-results

Q: Which statement of Accelerate's finding about throughput and stability is correct?
- High performers trade stability for speed, so a team must choose which of the two metric groups to optimise
- Throughput and stability are uncorrelated, so each group must be measured and optimised by separate teams
- High performers do better on throughput and on stability together, so the two groups need not trade off
- Stability rises only as throughput falls, so slowing deployments is the reliable path to fewer failures
<!-- YW5zOjI= -->
> Accelerate ch 2 found throughput and stability move together in high performers rather than trading off; small batches, CI, deployment automation and test automation predict both. The metrics measure the system, not individuals, and should not become team targets.
> Ref: rules/13_delivery-impact.md, Key concepts (DORA metrics); Aula/class-13 deck, "DORA's current metric set", "Definition: the four key measures (Accelerate ch 2)"; Forsgren, Humble & Kim, Accelerate, ch 2 (Measuring Performance)

Q: Which statement of the DORA 2025 report's conclusion about AI is correct and complete?
- AI raises delivery performance in every organization, so its effect does not depend on the existing system
- AI lowers delivery performance in every organization, so teams should defer adoption until tools mature
- AI has no measurable effect on delivery, so any change in DORA metrics after adoption is pure coincidence
- AI amplifies an organization's existing strengths and weaknesses, so returns depend on the surrounding system
<!-- YW5zOjM= -->
> DORA 2025 frames AI as an amplifier: strong platforms, small batches and good testing decide whether it helps. DORA 2024 had found adoption associated with lower throughput and stability despite individual gains. Survey associations are not causal and do not measure your team.
> Ref: rules/13_delivery-impact.md, Key concepts (AI and delivery outcomes); Aula/class-13 deck, "What the evidence says (and does not)"

## empirics

Q: The lab compares lead time and change failure rate of agent PRs with your own PRs over two weeks. Which threats must the report address?
- None, since both groups ran through the same pipeline, so any difference is caused by who wrote each PR
- Small counts, and PRs not matched on task type and size, so differences may reflect task mix, not authorship
- Only flaky tests, since every other source of variation cancels out when both groups share the pipeline
- Only reviewer bias, since a human reviews both groups and may approve the agent's PRs faster on average
<!-- YW5zOjE= -->
> Two weeks yields few PRs, so the counts must be reported. Agent and human PRs differ in task type and size, a selection threat; comparisons must match them, and "AI made us faster" stays a hypothesis tested with lead time, failure rate and rework per change type. With six and four deployments one more failure moves a change fail rate by 17 to 25 points and the 95% intervals span most of $[0,1]$; when agents get the small, easy issues, pooled rates can even reverse within every size stratum (Simpson's paradox), so randomize within strata for a causal claim.
> Ref: rules/13_delivery-impact.md, Key concepts (AI and delivery outcomes) and Common pitfalls; Aula/class-13 deck, "Comparing agent and human changes: threats and design", "Worked example 3: the other metrics, and the reply", "Lab brief"

Q: DORA 2024 and the METR trial both report negative results for AI. How should their evidence be weighed?
- Both are randomized trials, so together they prove that AI tools slow down every team in every setting
- DORA 2024 is a survey association, not causal; METR is one randomized setting; neither measures your own team
- Both are surveys of perception, so neither carries weight against a team's own sense of being faster now
- DORA 2024 is causal and METR is anecdotal, so the survey's result should outweigh the trial's in practice
<!-- YW5zOjE= -->
> DORA 2024 found adoption associated with lower throughput and stability; association is not causation. METR randomized tasks to allow or disallow AI, so it is causal but narrow: experts, familiar repos, early-2025 tools. Both say measure your own workflow; self-reports are not measurements.
> Ref: rules/13_delivery-impact.md, Key concepts (AI and delivery outcomes); Aula/class-13 deck, "What the evidence says (and does not)"

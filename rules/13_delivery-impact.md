# Unit 13 - Delivery, operations and measuring the impact of AI

> **Class** - 13 (deck: Aula/class-13/class-13-delivery-impact.pdf; lab: Labs/lab-13-delivery-impact/)
> **Main book** - Humble & Farley, *Continuous Delivery*, ch 1 (The Problem of Delivering Software), ch 3 (Continuous Integration), ch 5 (Anatomy of the Deployment Pipeline), ch 7 (The Commit Stage), ch 10 (Deploying and Releasing Applications)
> **Other refs** - Winters, Manshreck & Wright, *Software Engineering at Google* (2020) Ch. 7 Measuring Engineering Productivity, Ch. 16 Version Control and Branch Management, Ch. 23 Continuous Integration, Ch. 24 Continuous Delivery; Huyen, *AI Engineering: Building Applications with Foundation Models* (2025) Ch. 10 AI Engineering Architecture and User Feedback (Monitoring and Observability, AI Pipeline Orchestration, User Feedback); Forsgren, Humble & Kim, *Accelerate*, ch 2 (Measuring Performance), ch 4 (Technical Practices), ch 5 (Architecture); Kleppmann, *Designing Data-Intensive Applications*, ch 1 (reliability); Bell et al., *Agile Application Security*, ch 13 (Operations and OpSec). Web: DORA, *State of AI-assisted Software Development 2025* https://dora.dev/research/2025/dora-report/ · Google SRE book https://sre.google/sre-book/table-of-contents/ (intro: https://sre.google/sre-book/introduction/) · Observability basics https://last9.io/blog/traces-spans-observability-basics/ · Spotify background coding agent https://engineering.atspotify.com/2025/11/spotifys-background-coding-agent-part-1 · Stripe Minions https://stripe.dev/blog/minions-stripes-one-shot-end-to-end-coding-agents · Ramp background agent https://builders.ramp.com/post/why-we-built-our-background-agent · Open SWE https://github.com/langchain-ai/open-swe · Claude Code headless / GitHub Actions https://code.claude.com/docs/en/common-workflows · GitHub Copilot docs https://docs.github.com/en/copilot · OpenAI Codex docs https://developers.openai.com/codex · METR RCT https://arxiv.org/abs/2507.09089
> **Model course** - CS146S F25 Wk 9 (Agents Post-Deployment: incident response and DevOps; guests from Resolve) and F26 Wk 8–9 (Background Agents; The Software Factory)

---

## Learning goals

- Design a deployment pipeline whose gates every change must pass, whoever wrote it.
- Run agents headless in CI and build an issue-to-PR pipeline with explicit authorization.
- Use observability (logs, metrics, traces, SLOs) and agents in incident triage without
  handing them production write access.
- Measure delivery with the DORA metrics and compare agent PRs with human PRs honestly.
- Explain why lines of code or "% of code written by AI" are not outcome measures.

## Key concepts

**The deployment pipeline** (CD ch 5): an automated path from commit to release; every
change triggers it, and each stage gives more confidence at more cost. The **commit stage**
(CD ch 7) compiles, runs unit tests and static analysis, and produces binaries in a few
minutes; later stages run acceptance, capacity and manual tests; **build binaries once**
and promote the same artifact. **CI** (CD ch 3): integrate to trunk at least daily, keep
the build green, fix a broken build first. **Release** (CD ch 10): automate deployment,
make rollback cheap, separate deployment from release (feature flags, canary, blue-green).

**Why this matters more with agents.** Agents increase the number and size of changes.
The pipeline is the one reviewer that never gets tired: if a check is not in CI, assume
generated code will eventually violate it. Large batches raise risk (Accelerate: working
in small batches is a capability that predicts performance), so limit diff size per agent PR.

**Gates for agent PRs** (stack from cheap to expensive):
1. Format, lint, type check, build with warnings as errors.
2. Unit and integration tests; changed-test detection (flag PRs that edit or delete tests).
3. SAST, SCA, secret scanning (Unit 10).
4. The eval suite for LLM-facing changes (Unit 11), with a threshold on pass rate.
5. Size and scope limits (files touched, forbidden paths such as `.github/**`, migrations).
6. Human review, scaled by risk (Unit 08). The agent never merges its own PR.

**Headless agents and issue-to-PR.** Coding agents have non-interactive modes (e.g.
`claude -p "<task>"` with an allowed-tools list; Claude Code's GitHub Actions integration;
Codex and Copilot cloud agents). An issue label or comment triggers a job that runs the
agent in an ephemeral runner with a scoped token, pushes a branch and opens a PR for
review. The background-agent write-ups (Spotify, Stripe, Ramp) share a pattern:
sandboxed environment per task, the same CI as humans, small PRs, a human approving merges.
The software-factory idea (F26 Wk 9) extends this to many parallel agents on a backlog.

**DORA metrics** (Accelerate ch 2): throughput = **deployment frequency** and **lead time
for changes** (commit to production); stability = **change failure rate** and **time to
restore service**. Accelerate's finding is that throughput and stability move together in
high performers rather than trading off. Measure the system, not individuals, and do not
turn the metrics into targets for teams. Check the current DORA report for the metric set
it now uses.

**AI and delivery outcomes.** The DORA 2025 report studies AI-assisted development across
organizations and frames AI as an amplifier of the existing system: teams with strong
platforms, small batches and good testing benefit more. The METR RCT (Unit 11) shows that
perceived speed-up and measured time can disagree. Treat "AI made us faster" as a
hypothesis to test with lead time, change failure rate and rework, per change type.

**Operations.** SRE (Google SRE book): SLIs, SLOs and error budgets decide how much risk a
release may take. Observability: logs (events), metrics (aggregates), traces (a request
across services, made of spans). Agents can triage (summarize alerts, correlate deploys
with error spikes, draft a runbook step) with read-only access; remediation needs a human
or a pre-approved, reversible action. Agile Application Security ch 13: harden and monitor
the build and deployment chain itself (pipeline credentials, runners, artifact integrity).

## Common pitfalls

- A pipeline that agents can modify in the same PR they are gated by.
- Long-lived tokens with write access in the agent's CI job.
- Measuring "AI-generated lines" or PR count instead of lead time and failure rate.
- Comparing agent PRs and human PRs without matching task type and size.
- Flaky tests retried into green, so the gate stops meaning anything.
- Letting an incident agent run write commands in production.
- Huge agent PRs that pass CI but cannot be reviewed.

## Code patterns

Issue-to-PR job with a headless agent (GitHub Actions; sketch):

```yaml
on:
  issues: { types: [labeled] }
jobs:
  agent:
    if: github.event.label.name == 'agent'
    runs-on: ubuntu-latest
    permissions: { contents: write, pull-requests: write }   # no admin, no secrets beyond the API key
    steps:
      - uses: actions/checkout@v4
      - run: |
          claude -p "Fix issue #${{ github.event.issue.number }}. Keep the diff small; add a test." \
            --allowedTools "Read,Edit,Bash(pytest *)"
        env: { ANTHROPIC_API_KEY: "${{ secrets.ANTHROPIC_API_KEY }}" }
      - run: gh pr create --fill --label agent-pr
        env: { GH_TOKEN: "${{ github.token }}" }
```

Flag PRs that touch tests or protected paths (Python, run in CI):

```python
import subprocess, sys
changed = subprocess.run(["git", "diff", "--name-only", "origin/main...HEAD"],
                         capture_output=True, text=True, check=True).stdout.split()
protected = [f for f in changed if f.startswith((".github/", "tests/", "migrations/"))]
if protected:
    print("Needs human review:", *protected, sep="\n  "); sys.exit(1)
```

Lead time and change failure rate from a PR log:

```python
import pandas as pd
prs = pd.read_csv("prs.csv", parse_dates=["first_commit", "deployed"])
prs["lead_h"] = (prs.deployed - prs.first_commit).dt.total_seconds() / 3600
print(prs.groupby("author_kind").agg(lead_median_h=("lead_h", "median"),
                                     cfr=("caused_incident", "mean"), n=("lead_h", "size")))
```

## Self-check questions

1. What belongs in the commit stage, and why must it stay fast?
2. Which gates would you add for agent PRs that you might skip for human PRs, and why?
3. Why should the agent's CI job not be able to edit the workflow that gates it?
4. Define the four DORA metrics and say which are throughput and which are stability.
5. Why is "percentage of code written by AI" a poor success metric?
6. How would you design a fair comparison of agent PRs and human PRs over two weeks?
7. What may an incident-triage agent do on its own, and what needs a human?

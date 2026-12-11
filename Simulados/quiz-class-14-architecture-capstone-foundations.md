---
quiz: "Class 14 — Architecture, the AI-Native Team and Capstone: foundations"
tags:
  foundations: "Foundations: the problem, what solved means, and how we know"
  formal-setup: "Formal definition of the problem"
  conditions: "Correctness and acceptance conditions"
  assumptions: "Working assumptions and what each one buys"
  formal-results: "How results are stated formally"
  empirics: "How results are measured and tested"
---

## foundations

Q: The course frames an architecture decision as an optimization with a particular target. Which target, and why can an agent not settle it alone?
- The best architecture by industry consensus, which an agent knows from training data better than a single team
- The least-worst trade-off for the few characteristics that matter here, set by drivers the agent lacks
- The architecture with the highest weighted score across every quality attribute, computed by the agent itself
- The style most common in open-source repos, since agents work best with patterns they have seen most often
<!-- YW5zOjE= -->
> Everything in architecture is a trade-off, and Hard Parts says there are no best practices for unique problems, only least-worst combinations. The business drivers and accountability sit outside the repo; agents are analysts that list options and argue sides, while the human decides.
> Ref: rules/14_architecture-capstone.md, Key concepts (Architectural thinking; Trade-off analysis); Aula/class-14 deck, Summary

Q: The capstone must be defended in a Brown-style review. What does the course take as the condition that the work is yours?
- You can explain any line and any ADR trade-off the reviewer picks without the agent, owning what you merged
- The agent's transcript shows that it wrote every line, so the author can point to the log for any question
- The suite is green in CI, so any line a reviewer points at is already justified by a passing test somewhere
- The project has more than one ADR, so every decision is already written down and need not be explained aloud
<!-- YW5zOjA= -->
> Defence means walking a reviewer through one PR line by line and one ADR's trade-offs without the agent. Pragmatic Programmer's sign your work becomes owning every line you merge; green tests and transcripts are evidence, not ownership.
> Ref: rules/14_architecture-capstone.md, Capstone specification and Key concepts (Team effectiveness); Aula/class-14 deck, capstone frames

## formal-setup

Q: Which list gives the sections of an Architecture Decision Record as FSA defines it, and which one turns a decision into a CI check?
- Problem, Solution, Benchmarks, Owner, Deadline; the Benchmarks section is the one that becomes a CI check
- Title, Options, Scores, Winner, Approval; the Scores section is the one that is turned into a check in CI
- Summary, Code, Tests, Reviewers, Status; the Tests section is the one that the pipeline runs on every build
- Title, Status, Context, Decision, Consequences, Compliance, Notes; Compliance is the one that becomes a check
<!-- YW5zOjM= -->
> An ADR has Title, Status, Context, Decision and Consequences; FSA adds Compliance and Notes. Compliance says how the decision will be checked, which the course implements as a fitness function in CI: prompts guide, builds enforce.
> Ref: rules/14_architecture-capstone.md, Key concepts (Architecture decisions); Aula/class-14 deck, ADR structure and ADR example frames

Q: Hard Parts ch 15 gives a method for trade-off analysis. Which description of the method matches the course?
- Find entangled dimensions, analyse coupling points, and assess trade-offs qualitatively over MECE options
- Assign every option a numeric score per attribute, weight the scores, and choose the option with the top total
- Ask an agent which option is better, then record its answer as the decision in an ADR for the team to follow
- Survey other teams' choices, adopt the majority option, and revisit it only when a production incident occurs
<!-- YW5zOjA= -->
> The method finds entangled dimensions, analyses coupling points, and assesses trade-offs, using MECE option lists, qualitative rather than invented quantitative comparison, modelled domain cases, and bottom line over overwhelming evidence. Invented scores look precise and fall into the out-of-context trap.
> Ref: rules/14_architecture-capstone.md, Key concepts (Trade-off analysis) and Common pitfalls; Aula/class-14 deck, trade-off method frame

## conditions

Q: When does the course count a capstone ADR as done?
- When the agent has drafted it after the code is built, so the record matches exactly what was implemented
- When the team has discussed it by email, so the decision and its reasons are preserved in the mail thread
- When it lists only the chosen option, since rejected options distract agents that later read the ADR file
- When it records context, options and consequences, with a compliance line a fitness function enforces
<!-- YW5zOjM= -->
> The capstone check is that every ADR has a compliance line and at least one is enforced by a fitness function that fails on a planted violation. ADRs written after the fact to justify the agent's output, and email-driven decisions, are listed anti-patterns; rejected options in the ADR stop an agent re-introducing them.
> Ref: rules/14_architecture-capstone.md, Capstone specification and Common pitfalls; Aula/class-14 deck, capstone checks table

Q: When does the course count the open-source part of the capstone as done?
- When the PR is opened against a project you do not own, whatever the maintainers decide to do with it later
- When the PR passes the project's CI, since a green check shows that the maintainers would accept the change
- When the agent has written the PR description, since that documents the AI use for the project's maintainers
- When a PR to a project you do not own is merged, follows its rules, discloses AI use if asked, with a transcript
<!-- YW5zOjM= -->
> The condition is a merged PR to a project you do not own, made with agent help, following the contribution rules and disclosing AI use where asked, with the transcript kept. A closed or never-reviewed PR does not count, and unasked-for, untested AI slop is a listed pitfall.
> Ref: rules/14_architecture-capstone.md, Capstone specification and Common pitfalls; Aula/class-14 deck, capstone pitfalls frame

## assumptions

Q: In the ticket-summary example, the async job wins because never lose a ticket dominates. What happens to the conclusion if the driver changes to the summary being needed to route the ticket instantly?
- Nothing, since the async job is the best practice for LLM calls and so wins under every possible driver
- The analysis becomes invalid, since a trade-off table may only be built for one driver at a time
- The conclusion may flip to the synchronous call, since the trade-off analysis is valid only for its drivers
- Both options become equal, since freshness and failure isolation always cancel each other in the table
<!-- YW5zOjI= -->
> The table compares latency, failure isolation, cost control, freshness and complexity; the decision follows from which driver dominates. Change the driver and the least-worst option can change, which is why the analysis, not just the conclusion, goes into the ADR.
> Ref: rules/14_architecture-capstone.md, Key concepts (Trade-off analysis); Aula/class-14 deck, sync versus async trade-off frame

Q: The AI-native team routes each task to the cheapest model that passes its eval. Which assumption does routing rest on, and what breaks without it?
- That larger models are always better, so routing only saves money and never changes the quality of the result
- That all models share one API key, so the gateway can switch models without any change to logging or policy
- That evals show which model passes which task; without them, routing is a guess that can degrade quality
- That every task needs the same model, so routing is mostly about load balancing across identical replicas
<!-- YW5zOjI= -->
> Routing to the cheapest model that passes presupposes per-task evals; adopting a gateway or routing without evals is a listed pitfall. The gateway centralizes keys, logging, policy and cost limits, and cost is tracked per outcome, such as per merged PR.
> Ref: rules/14_architecture-capstone.md, Key concepts (The AI-native team) and Common pitfalls; Aula/class-14 deck, AI-native team frame

## formal-results

Q: Which statement gives FSA's two laws of software architecture correctly?
- Every system should be split into services, and the data must always live with its service
- Everything in software architecture is a trade-off, and why is more important than how
- Simplicity beats every other characteristic, and how a system works matters more than why
- The best architecture is the one with the most features, and every decision must be final
<!-- YW5zOjE= -->
> The first law says every architectural choice trades one characteristic against another; the second says the reasoning matters more than the mechanism, which is why ADRs record context and consequences. An agent can draft the how; the why comes from drivers it does not own.
> Ref: rules/14_architecture-capstone.md, Key concepts (Architectural thinking); Aula/class-14 deck, architectural thinking frame

Q: Which statement of the course's rule for an ADR with a checkable property is correct and complete?
- The ADR is linked as agent context and also gets a fitness function in CI, since prompts guide and builds enforce
- The ADR is linked from CLAUDE.md, and that is enough, since an agent that reads the ADR will never violate it
- The ADR is enforced by human review alone, since a fitness function cannot express an architectural rule at all
- The ADR is checked by asking an agent to list contradicting code, and that list is treated as the verdict on it
<!-- YW5zOjA= -->
> Linking ADRs into agent context tells the agent why; enforcement needs a build check, such as a test that fails if Tickets.Api references the LLM client assembly. Agent drift detection is review input, not truth.
> Ref: rules/14_architecture-capstone.md, Key concepts (Architecture decisions); Aula/class-14 deck, ADRs with agents frame

## empirics

Q: The capstone's eval suite for any LLM feature must meet a measurable check. Which one, and what threat does it guard against?
- A single successful demo run, since a working demo shows the feature behaves as intended for users
- A judge model's overall quality score, since it scales better than tests and needs no human calibration
- 20+ tasks with pass rates, 95% CIs and cost per run, guarding against reading noise as improvement
- A public benchmark score for the chosen model, since it transfers directly to the capstone's own feature
<!-- YW5zOjI= -->
> The checks table asks for 20 or more tasks or cases, pass rates with 95% confidence intervals, and cost per run, as in Class 11. A demo is not an eval; a public benchmark does not transfer to your code; an uncalibrated judge is a listed eval pitfall.
> Ref: rules/14_architecture-capstone.md, Capstone specification; Aula/class-14 deck, capstone checks table

Q: The course says whether AI spend turns into faster shipping is an empirical question. How should an AI-native team measure it?
- By the number of seats licensed, since more seats means more developers are using the tools every day
- By cost per outcome, such as tokens per merged PR, tracked next to the DORA delivery metrics
- By lines generated per developer, since more output per head shows that the spend is paying for itself
- By the share of developers who say they feel faster, since perceived speed predicts delivery gains
<!-- YW5zOjE= -->
> Cost is an engineering metric tracked per outcome, per merged PR or solved task, not per seat, next to the DORA metrics. Lines generated is an output; perception is not a measurement, as METR showed. SlopCodeBench adds a quality view: how code degrades as agents extend it.
> Ref: rules/14_architecture-capstone.md, Key concepts (The AI-native team; Software taste); Aula/class-14 deck, AI-native team frame

---
quiz: "Class 14 — Architecture, the AI-Native Team and Capstone: concepts"
tags:
  arch-thinking: "Architectural thinking and agents"
  tradeoffs: "Trade-off analysis"
  adr: "Architecture decisions and ADRs"
  ai-native-team: "The AI-native team"
---

## arch-thinking

Q: Which pair states the laws of software architecture from Fundamentals of Software Architecture?
- Every system should follow the best practice for its domain; how a design works matters more than why
- Simple designs always beat complex ones; a decision made early is cheaper than the same decision later
- Every architecture characteristic must be supported; a design should be fixed before any coding starts
- Everything in software architecture is a trade-off; why a decision was made matters more than how
<!-- YW5zOjM= -->
> The First Law is that everything in software architecture is a trade-off; the Second is that why is more important than how. The first distractor inverts both: there are no best practices for unique problems, and the reasoning behind a decision is what must be recorded. Supporting every characteristic is impossible; the goal is the least worst architecture.
> Ref: rules/14_architecture-capstone.md, Key concepts (Architectural thinking); Richards & Ford, Fundamentals of Software Architecture, ch 2 (Architectural Thinking)

Q: According to the course, why can a coding agent not make an architecture decision on its own?
- Agents cannot generate code for distributed systems, so any decision involving services is beyond them
- The decision rests on business drivers mostly outside the repo, and the agent owns no consequences
- Agents are barred by their providers from writing ADRs, so the record must always be drafted by a human
- Architecture decisions require numeric scoring, and agents are too imprecise to compute weighted scores
<!-- YW5zOjE= -->
> A trade-off is only decidable with context such as business drivers, team skills, budget, regulation and time horizon, most of which is not in the repository; and accountability for the consequences stays with people. Agents are useful analysts that list options, argue the opposing side and draft the ADR. Invented numeric scores are a named pitfall, not a requirement.
> Ref: rules/14_architecture-capstone.md, Learning goals and Key concepts (Architectural thinking); deck class-14, "What agents cannot decide for you"
> Similar: rules/14_architecture-capstone.md, Self-check question 1

## tradeoffs

Q: A developer asks an agent "microservices or a modular monolith, which is better?" without stating any drivers. Which trap from the Hard Parts trade-off method does this invite?
- The out-of-context trap: a generic verdict that ignores the one factor that dominates in this system
- The groundhog-day trap: the same decision is re-discussed because nobody recorded why it was made
- The MECE trap: the options overlap, so the comparison double-counts the benefits of both styles
- The snake-oil trap: the agent sells a product, so its recommendation is biased toward one vendor
<!-- YW5zOjA= -->
> The out-of-context trap is a comparison that ignores the factor that dominates in your situation; an agent asked "which is better?" without drivers falls straight into it. Give it your drivers and ask for the trade-offs, not the winner. Groundhog day is an ADR anti-pattern about unrecorded reasons, and MECE lists are a technique, not a trap.
> Ref: rules/14_architecture-capstone.md, Key concepts (Trade-off analysis); Ford, Richards, Sadalage & Dehghani, Software Architecture: The Hard Parts, ch 15 (Build Your Own Trade-Off Analysis)
> Similar: rules/14_architecture-capstone.md, Self-check question 3

Q: What are the three steps of the Hard Parts method for building your own trade-off analysis?
- Gather requirements, score each option on a weighted matrix, and pick the option with the top score
- Ask the agent for a recommendation, prototype the winner, and record the result as an ADR afterwards
- Find entangled dimensions, analyse coupling points, and assess the trade-offs between the options
- List the best practices, check which ones the system violates, and fix those violations by priority
<!-- YW5zOjI= -->
> The method is: find entangled dimensions, analyse coupling points, assess trade-offs. Its techniques prefer honest qualitative comparison to invented quantitative scores, which is why a weighted matrix is tempting but wrong. Writing an ADR after the fact to justify what was built is a named pitfall.
> Ref: rules/14_architecture-capstone.md, Key concepts (Trade-off analysis) and Common pitfalls; Ford, Richards, Sadalage & Dehghani, Software Architecture: The Hard Parts, ch 15 (Build Your Own Trade-Off Analysis)
> Similar: rules/14_architecture-capstone.md, Self-check question 3

Q: A ticket system must never lose a ticket, even when the LLM provider is down. Where should the LLM call that summarizes each new ticket live?
- Synchronously in the request path, since the summary is then available as soon as the ticket is saved
- In an asynchronous job after the ticket is saved, so a provider outage cannot block ticket creation
- In the client browser, so the server never depends on the provider and the cost moves to the user side
- Synchronously with a long timeout, since retries inside the request will absorb any provider outage
<!-- YW5zOjE= -->
> With "never lose a ticket" as the dominant driver, an asynchronous job wins: the ticket is saved first and the job retries, at the cost of a queue, idempotency and summaries that lag. A synchronous call gives fresher summaries but lets an outage block ticket creation. A different driver, such as needing the summary to route the ticket instantly, could flip the decision.
> Ref: rules/14_architecture-capstone.md, Key concepts (Trade-off analysis); deck class-14, "Worked trade-off: where does the LLM call live?"

## adr

Q: A team keeps re-debating the same database choice because nobody wrote down why it was made. Which architecture-decision anti-pattern is this?
- Covering your assets, where the team avoids deciding at all for fear of turning out to be wrong
- Email-driven architecture, where the decision exists but is lost inside a long message thread
- Armchair architecture, where a distant architect decides without understanding the code in detail
- Groundhog day, where the same decision is re-discussed because the reason was never recorded
<!-- YW5zOjM= -->
> Fundamentals of Software Architecture names three decision anti-patterns: covering your assets (never deciding), groundhog day (re-deciding because the reason was not recorded) and email-driven architecture (decisions lost in messages). Re-debating for lack of a recorded reason is groundhog day; an ADR log prevents it. The armchair architect is an architect personality, not a decision anti-pattern.
> Ref: rules/14_architecture-capstone.md, Key concepts (Architecture decisions; Team effectiveness); Richards & Ford, Fundamentals of Software Architecture, ch 19 (Architecture Decisions)
> Similar: rules/14_architecture-capstone.md, Self-check question 4

Q: Why does keeping ADRs in the repository help when agents write much of the code?
- An ADR in context tells the agent why an option was rejected, so it does not re-introduce that option
- ADRs replace the need for fitness functions, since an agent that reads them will always follow them
- ADRs let the agent make the next architecture decision itself, since it can copy the earlier reasoning
- ADRs shrink the agent's context, since they are shorter than the code they describe and replace it
<!-- YW5zOjA= -->
> ADRs are short, stable and explain why, which makes them ideal agent context: an ADR in context stops an agent from helpfully re-introducing a rejected option. They do not replace enforcement; any ADR with a checkable rule still gets a fitness function in CI, because prompts guide and builds enforce.
> Ref: rules/14_architecture-capstone.md, Key concepts (Architecture decisions); deck class-14, "Keeping agents inside the architecture"
> Similar: rules/14_architecture-capstone.md, Self-check question 2

Q: Which section of an Architecture Decision Record turns a decision into something CI can check?
- Context, because it lists the forces and options, which a test can then compare against the codebase
- Consequences, because it lists the good and bad results, which a CI job can measure after the release
- Compliance, because it states how the decision will be checked, for example by a fitness function
- Status, because a proposed or superseded value tells the CI pipeline which of the rules to enforce
<!-- YW5zOjI= -->
> An ADR has Title, Status, Context, Decision and Consequences, and Fundamentals of Software Architecture adds Compliance and Notes. Compliance says how the decision will be verified, such as an architecture test that fails the build on a forbidden reference. Consequences describe effects; they do not define a check.
> Ref: rules/14_architecture-capstone.md, Key concepts (Architecture decisions) and Code patterns; Richards & Ford, Fundamentals of Software Architecture, ch 19 (Architecture Decisions)
> Similar: rules/14_architecture-capstone.md, Self-check question 2

## ai-native-team

Q: What does an LLM gateway give an AI-native team?
- A faster model, since requests through a gateway skip the provider's queue and are served first
- One central place for API keys, request logging, usage policy and cost limits across all teams
- A replacement for evals, since the gateway's logs show which model is best for every task type
- A vetted catalogue of MCP servers that developers may install, with audits of each tool's code
<!-- YW5zOjE= -->
> An LLM gateway centralizes keys, logging, policy and cost limits. A vetted catalogue of MCP servers is a different platform piece, the MCP portal. Logs do not replace evals: routing still needs measurements of which model passes which task.
> Ref: rules/14_architecture-capstone.md, Key concepts (The AI-native team)
> Similar: rules/14_architecture-capstone.md, Self-check question 5

Q: A team adopts model routing to cut its LLM costs. What must exist for the routing to be sound?
- A vendor benchmark leaderboard, since public scores show which model is best at each kind of task
- A per-seat licence count, since cost is tracked per developer rather than per completed outcome
- A single default model for everything, since routing between models makes results unreproducible
- An eval for each kind of task, so each task goes to the cheapest model that still passes it
<!-- YW5zOjM= -->
> Model routing sends each task to the cheapest model that passes its eval, and adopting a gateway or routing without evals is a named pitfall. Public benchmarks measure someone else's code with someone else's harness, and cost is tracked per outcome, such as per merged PR or solved task, not per seat.
> Ref: rules/14_architecture-capstone.md, Key concepts (The AI-native team), Common pitfalls and Code patterns
> Similar: rules/14_architecture-capstone.md, Self-check question 5

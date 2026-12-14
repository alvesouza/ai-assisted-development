---
quiz: "Class 14 — Architecture, the AI-Native Team and Capstone: concepts"
tags:
  foundations: "Foundations: dominance, weighted scores and routing by eval"
  tradeoffs: "Trade-off analysis"
  adr: "Architecture decisions and ADRs"
  ai-native-team: "The AI-native team"
---

## foundations

Q: A decision has a MECE list of options $O$ and a set of dimensions $D$; option $o_i$ dominates $o_j$ if it is at least as good on every dimension and strictly better on one. Which statement of the course's least-worst result is correct?
- With a dominant option a weighted score must still confirm it; otherwise the option winning the most dimensions is chosen and needs no driver ranking
- With no dominant option the non-dominated set is empty, so every option loses something and the decision should wait until more information arrives
- With a dominant option every ranking of the drivers picks it, so it is design; otherwise two or more are non-dominated and choosing needs a driver ranking
- With no dominant option a unique non-dominated option still exists and is found by summing the ratings, so the ranking of the drivers never changes the choice
<!-- YW5zOjI= -->
> (a) If $o^\ast$ dominates all, every ranking of $D$ picks it: no trade-off analysis, it is design and an agent may make it. (b) Otherwise the non-dominated set $P$ has at least two members, and choosing any $o\in P$ gives up some dimension on which another member is strictly better; whether that loss is acceptable depends on how the dimension ranks among the drivers, which is not a property of the options. This is the First Law stated about orderings, and it explains the Second: the why, the ranking of drivers, is all that separates members of $P$. Counting dimensions won is a hidden equal weighting, and deferring is the Covering Your Assets anti-pattern.
> Ref: rules/14_architecture-capstone.md, Key concepts (Trade-off analysis); Aula/class-14 deck, "Trade-off analysis: the objects", "Proposition 1: real decisions have no winner, only a least-worst choice", "Proposition 1: proof, and why weighted scores mislead"; Ford, Richards, Sadalage & Dehghani, Software Architecture: The Hard Parts, ch 1

Q: Two options are rated on two dimensions as $A=(a,b)$ and $B=(b,a)$ with $a>b$, and scored by $S=w\,d_1+(1-w)\,d_2$ with $0<w<1$. Which statement about $S_A-S_B$, and its lesson, is correct?
- $S_A-S_B=(a-b)(2w-1)$, so $A$ wins iff $w>\tfrac12$: the weight decides, and a table of invented scores hides that choice
- $S_A-S_B=(a-b)(1-2w)$, so $A$ wins iff $w<\tfrac12$: the weight decides, and a table of invented scores hides that choice
- $S_A-S_B=(a-b)\,w$, so $A$ wins for every $w$: the ratings decide, and the weights only scale the size of the winning margin
- $S_A-S_B=(a+b)(2w-1)$, so $A$ wins iff $w>\tfrac12$: the sum of the ratings decides, so precise ratings are what matter most
<!-- YW5zOjA= -->
> $S_A=wa+(1-w)b$ and $S_B=wb+(1-w)a$, so $S_A-S_B=w(a-b)-(1-w)(a-b)=(a-b)(2w-1)$, positive iff $w>\tfrac12$. The arithmetic only restates the weight: whoever picked $w$ made the decision. A score table such as "microservices 7.4, monolith 6.9" hides the weights nobody chose, which is why *The Hard Parts* keeps comparisons qualitative and asks for the drivers explicitly. The sign-flipped version swaps the roles of the dimensions; the other two drop a term of the difference.
> Ref: rules/14_architecture-capstone.md, Key concepts (Trade-off analysis) and Common pitfalls; Aula/class-14 deck, "Proposition 1: proof, and why weighted scores mislead", "Pitfalls 2: trade-off analysis"; Ford, Richards, Sadalage & Dehghani, Software Architecture: The Hard Parts, ch 15 (Build Your Own Trade-Off Analysis)

Q: For one task kind, each agent configuration $c$ has a measured pass rate $\hat p_c$ and cost per task $\kappa_c$ on that kind's eval. With a floor $\tau$, let $F(\tau)=\{c:\hat p_c\ge\tau\}$; the rule routes to $\arg\min_{c\in F(\tau)}\kappa_c$, or escalates to a human if $F(\tau)$ is empty. Which statement is correct?
- Raising $\tau$ never lowers the routed cost, but routing on a lower confidence bound $L_c\le\hat p_c$ acts like lowering the floor, so cheaper configurations become eligible
- Raising $\tau$ can lower the routed cost, since a stricter floor removes costly configurations that barely passed; a lower bound $L_c\le\hat p_c$ changes nothing at large $n$
- Raising $\tau$ never changes the routed cost, since the cheapest configuration that passes at one floor passes at all; a lower bound $L_c\le\hat p_c$ only widens error bars
- Raising $\tau$ never lowers the routed cost, and routing on a lower confidence bound $L_c\le\hat p_c$ acts like raising the floor: cost never falls, escalation grows likelier
<!-- YW5zOjM= -->
> If $\hat p_c\ge\tau_2\ge\tau_1$ then $\hat p_c\ge\tau_1$, so $F(\tau_2)\subseteq F(\tau_1)$, and a minimum over a subset is never smaller; an empty $F(\tau_1)$ has only empty subsets. Since $L_c\le\hat p_c$, $\{c:L_c\ge\tau\}\subseteq\{c:\hat p_c\ge\tau\}$, the same argument. A stricter floor is a purchase of fewer bad merges at a higher price per task. Routing on point estimates from 50 tasks is optimistic: in the worked example both the normal and the Wilson interval for a 0.94 pass rate reach below a 0.9 floor.
> Ref: rules/14_architecture-capstone.md, Key concepts (The AI-native team) and Code patterns; Aula/class-14 deck, "Proposition 2: properties of cost-floor routing", "Proposition 2: proof and what it means", "Worked example 2: step (d), answer and interpretation"; Huyen, *AI Engineering* (2025), Ch. 10 AI Engineering Architecture and User Feedback (model router and gateway)

## tradeoffs

Q: A developer asks an agent "microservices or a modular monolith, which is better?" without stating any drivers. Which trap from the Hard Parts trade-off method does this invite?
- The out-of-context trap: a generic verdict that ignores the one factor that dominates in this system
- The groundhog-day trap: the same decision is re-discussed because nobody recorded why it was made
- The MECE trap: the options overlap, so the comparison double-counts the benefits of both styles
- The snake-oil trap: the agent sells a product, so its recommendation is biased toward one vendor
<!-- YW5zOjA= -->
> The out-of-context trap is a comparison that ignores the factor that dominates in your situation: the book's shared-service-versus-library matrix favours the library overall until the actual context changes the criteria. An agent asked "which is better?" without drivers falls straight into it; give it your drivers and ask for the trade-offs and the counter-case, not the winner. Groundhog Day is an ADR anti-pattern about unrecorded reasons, and MECE lists are a technique, not a trap.
> Ref: rules/14_architecture-capstone.md, Key concepts (Trade-off analysis); Aula/class-14 deck, "Trade-off techniques 2: context, cases, bottom line, no evangelism", "Build your own trade-off analysis (The Hard Parts ch 15)"; Ford, Richards, Sadalage & Dehghani, Software Architecture: The Hard Parts, ch 15 (Build Your Own Trade-Off Analysis)
> Similar: rules/14_architecture-capstone.md, Self-check question 3

Q: A ticket system must never lose a ticket, even when the LLM provider is down. Where should the LLM call that summarizes each new ticket live?
- Synchronously in the request path, since the summary is then available as soon as the ticket is saved
- In an asynchronous job after the ticket is saved, so a provider outage cannot block ticket creation
- In the client browser, so the server never depends on the provider and the cost moves to the user side
- Synchronously with a long timeout, since retries inside the request will absorb any provider outage
<!-- YW5zOjE= -->
> FSA's rule is "synchronous by default, asynchronous when necessary". With "never lose a ticket" as the dominant driver, asynchrony is necessary: the ticket is saved first and an idempotent job retries, at the cost of a queue, retries and summaries that lag. A synchronous call gives fresher summaries but lets an outage block ticket creation, and a long timeout only makes the user wait for the outage. A different driver, such as needing the summary to route the ticket instantly, could flip the decision.
> Ref: rules/14_architecture-capstone.md, Key concepts (Trade-off analysis); Aula/class-14 deck, "Worked example 4: where does the LLM call live?", "Worked example 4: answer as an ADR"

Q: A ticketing system's intake needs high availability and elasticity, while its monthly reporting needs neither. Using FSA's notion of an architecture quantum, which conclusion follows?
- One database means one quantum, so the system must stay a monolith whatever characteristics its parts need
- Elasticity always requires microservices, so every part, reporting included, should be split into services
- Two different sets of characteristics mean two quanta, which justifies a distributed architecture here
- Reporting needs no characteristics, so it can share intake's quantum and inherit its availability needs
<!-- YW5zOjI= -->
> An architecture quantum is an independently deployable artifact with high functional cohesion and synchronous connascence. One set of characteristics suggests a monolith is suitable; different sets in different parts imply a distributed architecture, because one quantum would force a single set to serve both. Intake and reporting have two sets, so two quanta are justified; a uniform internal tool would stay a modular monolith, which is also simpler for agents to change and test end to end. A shared database makes one quantum today, but that describes the current design rather than deciding the right one.
> Ref: rules/14_architecture-capstone.md, Key concepts (Choosing a style); Aula/class-14 deck, "Architecture quantum: one set of characteristics or several?", "Exercise 4: what pushes toward distribution? (Lista L14, Q2)", "Choosing a style: the three determinations (FSA ch 18)"

## adr

Q: A team keeps re-debating the same database choice because nobody wrote down why it was made. Which architecture-decision anti-pattern is this?
- Covering your assets, where the team avoids deciding at all for fear of turning out to be wrong
- Email-driven architecture, where the decision exists but is lost inside a long message thread
- Armchair architecture, where a distant architect decides without understanding the code in detail
- Groundhog day, where the same decision is re-discussed because the reason was never recorded
<!-- YW5zOjM= -->
> Fundamentals of Software Architecture names three decision anti-patterns that usually follow a progressive flow: covering your assets (never deciding), groundhog day (re-deciding because the reason was not recorded) and email-driven architecture (decisions lost in messages). Re-debating for lack of a recorded reason is groundhog day; the remedy is technical and business justification in an ADR. The agent-era version is an agent re-introducing the rejected option in every new session. The armchair architect is an architect personality, not a decision anti-pattern.
> Ref: rules/14_architecture-capstone.md, Key concepts (Architecture decisions; Team effectiveness); Aula/class-14 deck, "Decision anti-patterns (FSA ch 19) and their agent versions"; Richards & Ford, Fundamentals of Software Architecture, ch 19 (Architecture Decisions)
> Similar: rules/14_architecture-capstone.md, Self-check question 4

Q: Under FSA's approval guidance, which criteria send an ADR to Proposed, so that the architect cannot self-approve it, and how does adopting a company-wide LLM gateway classify?
- Any change that touches more than one service, or any new library; the gateway is one new service, so the architect may set it to Accepted
- Cost above an agreed limit, cross-team impact or security implications; the gateway meets all three, so it stays Proposed for a review board
- Cost above an agreed limit, cross-team impact or security implications; the gateway is internal tooling, so none apply and it is Accepted
- Disagreement among developers or an ADR drafted by an agent; the gateway ADR was agent-drafted, so it stays Proposed until a human rewrites it
<!-- YW5zOjE= -->
> FSA's three criteria are cost above an agreed limit (licences, hardware, effort as hours times the FTE rate), cross-team impact, and security implications; any one means a lead architect or review board approves. A gateway has a recurring cost, changes every team's call path, and concentrates keys and logs, so it meets all three. Switching one service's model inside an approved budget, with unchanged data handling, meets none and may be Accepted by the architect. Who drafted the ADR does not matter; self-approving a Proposed ADR is a listed pitfall.
> Ref: rules/14_architecture-capstone.md, Key concepts (Architecture decisions); Aula/class-14 deck, "Justifying and approving a decision (FSA ch 19)", "Exercise 2: when must an ADR stay Proposed? (Lista L14, Q6)", "Worked example 3: the ADR (b)"; Richards & Ford, Fundamentals of Software Architecture, ch 19 (Architecture Decisions)

## ai-native-team

Q: What does an LLM gateway give an AI-native team?
- A faster model, since requests through a gateway skip the provider's queue and are served first
- One central place for API keys, request logging, usage policy and cost limits across all teams
- A replacement for evals, since the gateway's logs show which model is best for every task type
- A vetted catalogue of MCP servers that developers may install, with audits of each tool's code
<!-- YW5zOjE= -->
> An LLM gateway centralizes keys, logging, policy and cost limits, and can route by task kind and fail over between providers. The entangled dimensions: enforcing policy needs a single choke point, and a choke point is an availability risk, so the gateway runs stateless and redundant, and a fitness function fails the build on direct SDK imports. A vetted catalogue of MCP servers is a different platform piece, the MCP portal. Logs do not replace evals: routing still needs measurements of which model passes which task.
> Ref: rules/14_architecture-capstone.md, Key concepts (The AI-native team); Aula/class-14 deck, "The AI-native team: platform pieces", "The LLM gateway as an architectural component"; Huyen, *AI Engineering* (2025), Ch. 10 AI Engineering Architecture and User Feedback (model router and gateway)
> Similar: rules/14_architecture-capstone.md, Self-check question 5

Q: An agent configuration $c$ costs $\kappa_c$ per attempt and passes with probability $\hat p_c$; each failed attempt adds a cost $r$ in review and rework. Which expression is the cost per solved task, and what happens as $r$ grows?
- $\frac{\kappa_c+(1-\hat p_c)\,r}{\hat p_c}$; as $r$ grows, a dearer configuration with a higher pass rate can become cheaper per outcome
- $\frac{\kappa_c}{\hat p_c}+r$; as $r$ grows, every configuration rises by the same amount, so the ranking by cost per outcome never changes
- $\kappa_c+(1-\hat p_c)\,r$; as $r$ grows, a dearer configuration with a higher pass rate can become the cheaper one per attempt made
- $\frac{\kappa_c\,\hat p_c+r}{1-\hat p_c}$; as $r$ grows, the cheapest configuration per attempt also stays the cheapest per outcome
<!-- YW5zOjA= -->
> Each attempt costs $\kappa_c$ plus $r$ with probability $1-\hat p_c$, and on average $1/\hat p_c$ attempts are needed per success, giving $\frac{\kappa_c+(1-\hat p_c)r}{\hat p_c}$. With $r=0$ this is $\kappa_c/\hat p_c$, which favours cheap configurations because it ignores what a failure costs; the failure term grows faster for the lower pass rate, so above a break-even $r^\ast$ the dearer, more reliable configuration is cheaper per outcome. Dropping the division gives cost per attempt, not per solved task. Measure $r$ in your team rather than assume it.
> Ref: rules/14_architecture-capstone.md, Key concepts (The AI-native team) and Common pitfalls; Aula/class-14 deck, "Cost per outcome, not cost per call", "Worked example 2: steps (a)--(c)", "Pitfalls 3: the AI-native team and the capstone"

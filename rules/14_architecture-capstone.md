# Unit 14 - Architecture, the AI-native team and capstone

> **Class** - 14 (deck: Aula/class-14/class-14-architecture-capstone.pdf; lab: Labs/lab-14-architecture-capstone/)
> **Main book** - Richards & Ford, *Fundamentals of Software Architecture*, ch 2 (Architectural Thinking), ch 18 (Choosing the Appropriate Architecture Style), ch 19 (Architecture Decisions), ch 22 (Making Teams Effective)
> **Other refs** - Ousterhout, *A Philosophy of Software Design* (2nd ed., 2021) Ch. 3 Working Code Isn't Enough (strategic vs tactical programming), Ch. 4 Modules Should Be Deep, Ch. 11 Design it Twice; Winters, Manshreck & Wright, *Software Engineering at Google* (2020) Ch. 1 What Is Software Engineering?; Ford, Richards, Sadalage & Dehghani, *Software Architecture: The Hard Parts*, ch 1 (What Happens When There Are No "Best Practices"?), ch 15 (Build Your Own Trade-Off Analysis); Forsgren, Humble & Kim, *Accelerate*, ch 7–11 (Management Practices for Software; Product Development; Making Work Sustainable; Employee Satisfaction, Identity, and Engagement; Leaders and Managers); Hunt & Thomas, *The Pragmatic Programmer* (1st ed.), ch 8 §41 Pragmatic Teams, §46 Pride and Prejudice; Russell & Norvig, *AIMA* 3rd ed., ch 26 (Philosophical Foundations), ch 27 (AI: The Present and Future); Biswas & Talukdar, *Building Agentic AI Systems*, ch 11 (Conclusion and Future Outlook). Web: SlopCodeBench https://scbench.ai · *Does AI Spending Translate to Faster Shipping?* https://substack.com/home/post/p-221357696 · DORA 2025 report https://dora.dev/research/2025/dora-report/ · Brown CSCI 2953A topic list https://cs.brown.edu/courses/csci2953a/ · CS146S https://themodernsoftware.dev
> **Model course** - CS146S F25 Wk 10 (What's Next for AI Software Engineering) and F26 Wk 10 (The AI-Native Team + The Future: MCP portals, LLM gateways, model routing and cost, software taste); final project and open-source contribution from CS146S F26 grading; Brown CSCI 1970KF/2953A for the handbook chapter

---

## Learning goals

- Make and record architecture decisions that an agent cannot make for you: identify the
  characteristics that matter, weigh trade-offs, and write an ADR.
- Run a trade-off analysis for your own context instead of copying a "best practice".
- Describe what an AI-native team changes (gateways, routing, cost, shared context, review
  load) and what it does not (ownership, judgment, accountability).
- Plan, build and defend a capstone project made with agents, end to end.

## Key concepts

**Architectural thinking** (FSA ch 2): architecture versus design is a spectrum; the
architect's job is to analyse trade-offs, understand business drivers and keep technical
breadth. The laws of software architecture (stated in FSA's introduction, ch 1): everything
in software architecture is a trade-off; *why* is more important than *how*. An agent can list options and draft code for each; it
does not own the business drivers or the consequences.

**Choosing a style** (FSA ch 18): decide from the architecture characteristics you
identified (Unit 12; FSA ch 4–5), the domain, data architecture, organizational factors and
team; decide monolith versus distributed first, then where data lives, then synchronous
versus asynchronous communication. Agents bias toward whatever pattern is common in their
training data; state the drivers in the prompt or spec.

**Architecture decisions** (FSA ch 19). Anti-patterns: *covering your assets* (never
deciding), *groundhog day* (re-deciding because the reason was not recorded), *email-driven
architecture* (decisions lost in messages). An **Architecture Decision Record** has
Title, Status, Context, Decision, Consequences (FSA adds Compliance and Notes). Keep ADRs in
the repo so agents can read them: an ADR in context stops an agent from "helpfully"
re-introducing a rejected option.

**Trade-off analysis** (*Hard Parts* ch 1, ch 15): there are no best practices for unique
problems, only least-worst combinations of trade-offs. Ch 15's method: find entangled
dimensions, analyse coupling points, assess trade-offs; its techniques include qualitative
rather than invented quantitative comparison, MECE lists, avoiding the "out-of-context"
trap, modelling relevant domain cases, preferring bottom line over overwhelming evidence,
and avoiding snake oil and evangelism. Use an agent to generate scenarios and
counter-arguments; keep the decision with a human.

**Team effectiveness** (FSA ch 22): architect personalities (control freak, armchair,
effective), elastic leadership, checklists (code completion, unit and functional testing,
release). Accelerate ch 7–11: lean management, small batches, customer feedback,
sustainable work, generative culture and transformational leadership predict delivery and
organizational performance. PP §41 *Pragmatic Teams*: no broken windows, communicate,
automate; §46 *Pride and Prejudice*: sign your work, which with agents means owning every
line you merge.

**The AI-native team** (F26 Wk 10): an **LLM gateway** centralizes keys, logging, policy
and cost limits; **model routing** sends each task to the cheapest model that passes its
eval (this repo's `/route` skill and `rules/model-routing.md`); **MCP portals** give a
vetted catalogue of servers; shared context (rule packs, `CLAUDE.md`/`AGENTS.md`, skills)
is versioned and reviewed like code. Cost is tracked per outcome (per merged PR, per
solved task), not per seat.

**Software taste.** Knowing what to leave out, what is simple enough, and when generated
code is "slop" (Unit 08). SlopCodeBench examines how code quality degrades as agents extend
their own code over many iterations; whether AI spend turns into faster shipping is an
empirical question (Unit 13). AIMA ch 26–27 frame the longer view: what intelligent agents
can and cannot be trusted with, and who is responsible.

## Capstone specification

Modelled on CS146S grading. **Self-study adaptation:** CS146S Fall 2026 weights the final
project 50%, open-source contributions 30%, weekly assignments 15%, participation 5%. Here
labs 01–13 stand in for the weekly assignments (15%), and "participation" becomes the
transcripts and journal kept through the course (5%); grade yourself with
`rules/00_estilo_avaliacao.md` rubrics or ask a reviewer agent to grade, then audit it.

1. **Project (50%).** A non-trivial system built end to end with agents (Python or C#):
   a written spec (Unit 02); at least three ADRs; tests audited for weak assertions and
   mutation score reported (Unit 07); an eval suite with error bars for any LLM feature
   (Unit 11); CI gates for agent PRs (Unit 13); a threat model and SAST in CI (Unit 10).
2. **Open-source contribution (30%).** One merged PR to a project you do not own, made with
   agent help, following the project's contribution rules and disclosing AI use where the
   project asks for it. Keep the transcript.
3. **Handbook chapter (15% here, folded into labs).** A Brown CSCI 2953A-style chapter on
   the workflows and failure modes you observed, drawn from your transcripts and the
   300-word reflections written without AI help.

Defence: present the project as in a code review (Brown CSCI 1970KF), explaining any line
the reviewer points at without the agent.

## Common pitfalls

- Letting the agent choose the architecture by default because its first draft runs.
- ADRs written after the fact to justify what the agent produced.
- Quantifying trade-offs with invented scores that look precise.
- Adopting a gateway or routing without evals to tell which model passes which task.
- Capstone scope too large to test, evaluate and secure within the time.
- Counting a contribution that was closed, or never reviewed, as done.

## Code patterns

ADR template kept in `docs/adr/0001-<slug>.md` (Markdown):

```markdown
# 1. Use a modular monolith for the first release
Status: Accepted (2026-12-11)
Context: two developers plus agents; one deployable; latency target from spec §3.
Decision: one .NET solution, modules per bounded context, in-process calls.
Consequences: simple deploys; module boundaries enforced by an architecture test.
Compliance: ArchUnitNET test in CI fails on cross-module references.
```

Route a task to the cheapest configuration that passes its eval (Python):

```python
def route(task_kind: str, results: dict[str, dict[str, float]], floor: float = 0.9) -> str:
    """results[config] = {'pass_rate': .., 'cost_per_task': ..} measured on task_kind's eval."""
    ok = {c: r for c, r in results.items() if r["pass_rate"] >= floor}
    return min(ok, key=lambda c: ok[c]["cost_per_task"]) if ok else "escalate-to-human"
```

## Self-check questions

1. Which decisions in your capstone did you make, and which did the agent make without asking?
2. What goes in each section of an ADR, and why does an ADR help an agent?
3. Walk through the *Hard Parts* ch 15 trade-off method for one decision in your project.
4. Name FSA's architecture-decision anti-patterns and how each shows up with agents.
5. What would an LLM gateway give your team, and what must still be measured to route models?
6. How would you show that AI spend improved delivery rather than activity?
7. What does "sign your work" (PP §46) require when most lines were generated?

# AI-Assisted Software Development - course page

Self-study course on using AI coding agents and LLMs to their full potential across the software
lifecycle. Code: Python and C#. Modelled on Stanford CS146S *The Modern Software Developer*,
with Cornell, Berkeley and Brown courses filling its gaps. Source: syllabus research of
2026-12-11 (`.agent/notes/syllabus-research.md`, verbatim). Programme, unit × book table and
missing books: `rules/99_course_program.md`.

## Model courses

### Primary: Stanford CS146S - The Modern Software Developer

- Site: <https://themodernsoftware.dev> (Fall 2026); archive <https://themodernsoftware.dev/fall2025>; Bulletin <https://bulletin.stanford.edu/course/cs-146s>
- Instructor: **Mihail Eric**. Fall 2025 TAs: Febie Lin, Brent Ju. Fall 2026: Head TA Isaac Kan; TAs Vijay Daita, Patrick Hua.
- 3 units; prerequisites CS111/CS161-level programming, CS221/229 recommended.
- Assignments (Fall 2025): <https://github.com/mihail911/modern-software-dev-assignments>
- Grading: Fall 2025 — final project 80%, weekly assignments 15%, participation 5%. Fall 2026 — final project 50%, open-source contributions 30%, weekly assignments 15%, participation 5%.

| Wk | Fall 2025 (Sep 22 - Dec 5) | Fall 2026 (Sep 22 - Dec 3) | Units here |
|---|---|---|---|
| 1 | Introduction to Coding LLMs and AI Development (how an LLM is made; power prompting) — *LLM Prompting Playground* | The Internals of Coding Agents (agent loop; core tools; system prompts) | 01, 02, 03 |
| 2 | The Anatomy of Coding Agents (agent from scratch; custom MCP server) — *First Steps in the AI IDE* | Advanced Context Engineering (RePPIT, spec-driven dev, MCP, tool design) | 02, 03, 04, 05 |
| 3 | The AI IDE (context management; PRDs for agents; guest Silas Alberti, Cognition) — *Build a Custom MCP Server* | Agent Skills and CLI (guest Lee Robinson) | 04, 05 |
| 4 | Coding Agent Patterns (agent manager; guest Boris Cherny, Claude Code) — *Coding with Claude Code* | Customizing Your Agent and Repository (CLAUDE.md vs AGENTS.md, hooks, subagents; guest Boris Cherny) | 05, 06 |
| 5 | The Modern Terminal (guest Zach Lloyd, Warp) — *Agentic Development with Warp* | Agent-Ready Codebases (guest Eno Reyes, Factory) | 05 |
| 6 | AI Testing and Security (SAST, DAST; guest Isaac Evans, Semgrep) — *Writing Secure AI Code* | Agentic Code Review (guest Silas Alberti) | 07, 08, 10 |
| 7 | Modern Software Support (AI code review; guest Tomas Reimers, Graphite) — *Code Review Reps* | Security (guest Isaac Evans) | 08, 10 |
| 8 | Automated UI and App Building (guest Gaspar Garcia, Vercel) — *Multi-stack Web App Builds* | Background Agents (guest Rajesh Bhatia, Cloudflare) | 06, 12 |
| 9 | Agents Post-Deployment (incident response; Resolve AI guests) | The Software Factory (guest Michele Catasta, Replit) | 13 |
| 10 | What's Next for AI Software Engineering (guest Martin Casado, a16z) — final project | The AI-Native Team + The Future (gateways, cost, software taste) | 14 |

CS146S gaps this course fills (syllabus §1): evaluation methodology (unit 11), legacy code and
refactoring (09), building LLM applications (12), security depth (10), testing theory (07), LLM
and agent foundations (01, 03).

### Supplements

| Course | Term / instructor | What it adds | URL |
|---|---|---|---|
| Cornell CS 6158 *Software Engineering in the Era of AI* | Fall 2026, Saikat Dutta | program analysis, testing, verification, agent security, evaluation (SWE-smith, SWE-EVO), code translation, flaky tests, reward hacking | <https://www.cs.cornell.edu/courses/cs6158/2026fa/> (schedule: `.../schedule.html`) |
| UC Berkeley CS294/194-196 *Large Language Model Agents* | Fall 2024, Dawn Song, Xinyun Chen | reasoning, ReAct, compound AI / DSPy, SWE-agent and OpenHands, RAG, agent safety; follow-ups *Advanced LLM Agents* Sp25, *Agentic AI* F25 (evals with error bars) | <https://rdi.berkeley.edu/llm-agents/f24>; <https://llmagents-learning.org/sp25>; <https://rdi.berkeley.edu/agentic-ai/f25> |
| Brown CSCI 1970KF *Agentic Studio* | Spring 2026 (Fisler, Krishnamurthi, Littman per Brown news) | method: transcripts, reflective journals, auditing agent tests, code-review defences | <https://cs.brown.edu/courses/csci1970kf/agentic-spr-2026/> |
| Brown CSCI 2953A *Engineering Complex Systems with Generative AI* | Spring 2027, not yet taught | 13-topic list used as a self-check in unit 14 | <https://cs.brown.edu/courses/csci2953a/> |

## Units

| # | Unit | Deck | Rule file | Lab |
|---|---|---|---|---|
| 01 | How LLMs work (for engineers) | `Aula/class-01/class-01-how-llms-work.pdf` | `rules/01_how-llms-work.md` | `Labs/lab-01-how-llms-work/` |
| 02 | Prompting and writing specifications | `Aula/class-02/class-02-prompting-specs.pdf` | `rules/02_prompting-specs.md` | `Labs/lab-02-prompting-specs/` |
| 03 | Anatomy of a coding agent | `Aula/class-03/class-03-coding-agent-anatomy.pdf` | `rules/03_coding-agent-anatomy.md` | `Labs/lab-03-coding-agent-anatomy/` |
| 04 | Tool use and MCP (incl. running MCP servers) | `Aula/class-04/class-04-tool-use-mcp.pdf` | `rules/04_tool-use-mcp.md` | `Labs/lab-04-tool-use-mcp/` |
| 05 | Context engineering and agent-ready repositories | `Aula/class-05/class-05-context-engineering.pdf` | `rules/05_context-engineering.md` | `Labs/lab-05-context-engineering/` |
| 06 | Agentic workflows (incl. orchestrating several agents on a large project) | `Aula/class-06/class-06-agentic-workflows.pdf` | `rules/06_agentic-workflows.md` | `Labs/lab-06-agentic-workflows/` |
| 07 | Testing and verifying AI-written code | `Aula/class-07/class-07-testing-ai-code.pdf` | `rules/07_testing-ai-code.md` | `Labs/lab-07-testing-ai-code/` |
| 08 | AI code review and design quality | `Aula/class-08/class-08-ai-code-review.pdf` | `rules/08_ai-code-review.md` | `Labs/lab-08-ai-code-review/` |
| 09 | Debugging, refactoring and legacy code | `Aula/class-09/class-09-legacy-refactoring.pdf` | `rules/09_legacy-refactoring.md` | `Labs/lab-09-legacy-refactoring/` |
| 10 | Security of AI-written code and agentic systems | `Aula/class-10/class-10-security-agentic.pdf` | `rules/10_security-agentic.md` | `Labs/lab-10-security-agentic/` |
| 11 | Evaluating coding agents and LLM features | `Aula/class-11/class-11-evals.pdf` | `rules/11_evals.md` | `Labs/lab-11-evals/` |
| 12 | Building LLM-powered applications | `Aula/class-12/class-12-llm-apps.pdf` | `rules/12_llm-apps.md` | `Labs/lab-12-llm-apps/` |
| 13 | Delivery, operations and measuring impact | `Aula/class-13/class-13-delivery-impact.pdf` | `rules/13_delivery-impact.md` | `Labs/lab-13-delivery-impact/` |
| 14 | Architecture, the AI-native team and capstone | `Aula/class-14/class-14-architecture-capstone.pdf` | `rules/14_architecture-capstone.md` | `Labs/lab-14-architecture-capstone/` |

## Self-study cadence

- **14 weeks**, one unit a week; or **12 weeks** merging 01–02 and 13–14.
- Per week (about 8–10 hours): deck + rule file (2 h) → readings from the rule header (2–3 h)
  → lab (4–5 h) → self-check questions and a 300-word reflection written without AI.
- Units 03–06 and 11 also study this repo's own Claude Code setup (`.claude/`, `rules/`,
  `tools/`); see "Using this repo's own Claude Code setup as a lab" in `README.md`.
- Capstone (unit 14) runs in parallel from week 10: a project built end to end with agents,
  one merged open-source contribution, and a "handbook chapter" from your transcripts.

## Self-assessment weights (modelled on CS146S Fall 2026, adapted)

| Component | Weight | Evidence |
|---|---|---|
| Capstone project | 50% | spec, ADRs, tests, evals, CI gates, security review (unit 14) |
| Open-source contribution | 30% | one merged PR made with agent help |
| Labs 01–13 | 15% | each lab's measurable target reported in `RESULTS.md` |
| Reflections and transcripts | 5% | `REFLECTION.md` and `transcript/` per lab |

Lists and mock exams (`/exam-gen`, `/exam-grade`) follow `rules/00_estilo_avaliacao.md`.

## Standing rules for every lab (from Brown Agentic Studio)

1. Commit the agent transcript of every AI-assisted session.
2. Write a 300-word reflection without AI help.
3. The agent's tests pass your review before its code does.

# Rule index

Grep this file to find the right pack. **Do not read packs to find a rule** — that is
the expensive path this index exists to avoid.

Packs are self-contained: every rule states its own mechanism and carries no citation,
so nothing here depends on an external library. Optional provenance for a curious
reader lives in `docs/09-bibliography.md` and is never required to apply a rule.

## Contract

| Pack | Covers | Skill |
|---|---|---|
| `core.md` | Tier 0: context budget, plan/verify, gates, scope | — |

## Engineering

| Pack | Covers | Skill |
|---|---|---|
| `context.md` | Retrieval ladder, graph/symbol tooling, cache hygiene | `/ctx` |
| `model-routing.md` | Model + effort selection, delegation over switching | `/route` |
| `codebase-work.md` | Reuse, refactor scope, minimal diff, doc comments, conventions | `/codebase` |
| `code-review.md` | Finding format, severity/confidence, verification | `/pr-review` |
| `security.md` | Secrets, input trust, supply chain, agent surface | — |
| `testing.md` | Test shape, determinism, property tests, fixtures | — |
| `agents.md` | Agent/subagent design, delegation limits, tools | `/agentforge` |
| `agent-integration.md` | API shape, run state, budgets, tool authority, rollout | `/agentapp` |

## Languages

| Pack | Covers | Skill |
|---|---|---|
| `lang-csharp.md` | C# / .NET | `/langpack` |
| `lang-python.md` | Python | `/langpack` |

## Domain

| Pack | Covers | Skill |
|---|---|---|

## Course content

Course rule files (tier-2, loaded on demand; not governance packs).

| File | Covers |
|---|---|
| `00_estilo_avaliacao.md` | Assessment style - lists, mock exams and grading (AI-Assisted Software Development) |
| `01_how-llms-work.md` | Unit 01 - How LLMs work (for engineers) |
| `02_prompting-specs.md` | Unit 02 - Prompting and writing specifications |
| `03_coding-agent-anatomy.md` | Unit 03 - Anatomy of a coding agent |
| `04_tool-use-mcp.md` | Unit 04 - Tool use and the Model Context Protocol |
| `05_context-engineering.md` | Unit 05 - Context engineering and agent-ready repositories |
| `06_agentic-workflows.md` | Unit 06 - Agentic workflows: autonomy, planning and multi-agent work |
| `07_testing-ai-code.md` | Unit 07 - Testing and verifying AI-written code |
| `08_ai-code-review.md` | Unit 08 - AI code review and design quality |
| `09_legacy-refactoring.md` | Unit 09 - Debugging, refactoring and legacy code with AI |
| `10_security-agentic.md` | Unit 10 - Security of AI-written code and agentic systems |
| `11_evals.md` | Unit 11 - Evaluating coding agents and LLM features |
| `12_llm-apps.md` | Unit 12 - Building LLM-powered applications |
| `13_delivery-impact.md` | Unit 13 - Delivery, operations and measuring the impact of AI |
| `14_architecture-capstone.md` | Unit 14 - Architecture, the AI-native team and capstone |
| `99_course_program.md` | Course programme - AI-Assisted Software Development |

## Rule citation

Rules are cited `<pack-id>#<number>` — e.g. `outbox-cdc#1`, `quant-ml#3`. Use the
citation in review comments, commit messages, and code comments where a non-obvious
constraint needs a reference.

## Editing

Use `/rulesmith`. One pack per change. `python tools/sync_rules.py` after every edit.
Never edit `CLAUDE.md`, `AGENTS.md`, or `.github/**` by hand — they are generated.

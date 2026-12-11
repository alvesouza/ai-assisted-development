# Labs

One lab per unit. Each lab folder holds a `README.md` with the statement (goal, setup,
tasks, measurable target, deliverable, readings); your code, results and transcripts go in
the same folder. Unit rule files: `rules/NN_<slug>.md`. Decks:
`Aula/class-NN/class-NN-<slug>.pdf`. Assignment links point to the CS146S Fall 2025
assignments repo https://github.com/mihail911/modern-software-dev-assignments where the
syllabus maps one.

## Index

| Lab | Unit | Language | Model-course link | Measurable target |
|---|---|---|---|---|
| [01](lab-01-how-llms-work/README.md) | How LLMs work | Python | CS146S F25 W1 readings (no assignment) | tokens/char by content type; distinct outputs of 20 at T=0 vs T=1; needle recall by depth x length |
| [02](lab-02-prompting-specs/README.md) | Prompting and specs | Python | [week1 LLM Prompting Playground](https://github.com/mihail911/modern-software-dev-assignments/tree/master/week1) | ambiguities logged and acceptance tests passed /10, spec v1 vs v2 |
| [03](lab-03-coding-agent-anatomy/README.md) | Anatomy of a coding agent | Python | F26 W1 "build Claude Code in 200 lines"; optional [week2](https://github.com/mihail911/modern-software-dev-assignments/tree/master/week2) | tasks solved /5, tool calls, tokens, bash refusals |
| [04](lab-04-tool-use-mcp/README.md) | Tool use and MCP | Python | [week3 Build a Custom MCP Server](https://github.com/mihail911/modern-software-dev-assignments/blob/master/week3/assignment.md) | description + output tokens at most 0.5x baseline, tasks passed /10 not lower; headless input tokens with `--strict-mcp-config` vs all servers |
| [05](lab-05-context-engineering/README.md) | Context engineering | Python | F26 W4–5 (no link published) | readiness checklist score and agent tasks passed /3, before vs after |
| [06](lab-06-agentic-workflows/README.md) | Agentic workflows | Python | [week4 Coding with Claude Code](https://github.com/mihail911/modern-software-dev-assignments/blob/master/week4/assignment.md) | time, tokens, diff size, tests passed, defects for 3 workflows + a multi-agent fan-out (merge conflicts, review time) |
| [07](lab-07-testing-ai-code/README.md) | Testing AI-written code | Python (C# variant) | none in CS146S; Brown "Auditing Testing" | mutation score agent vs your tests; surviving mutants; test edits by the agent |
| [08](lab-08-ai-code-review/README.md) | AI code review | C# | [week7 Code Review Reps](https://github.com/mihail911/modern-software-dev-assignments/tree/master/week7) | recall on 10 planted defects, you vs AI; false positives |
| [09](lab-09-legacy-refactoring/README.md) | Legacy code and refactoring | C# | none in CS146S; SWE-bench method | issues fixed /3; coverage and complexity before/after; characterization tests changed (target 0) |
| [10](lab-10-security-agentic/README.md) | Security | Python | [week6 Writing Secure AI Code](https://github.com/mihail911/modern-software-dev-assignments/blob/master/week6/assignment.md) | canary leaks /10 per mitigation layer; Semgrep findings before/after |
| [11](lab-11-evals/README.md) | Evals | Python | none in CS146S; Berkeley Agentic AI F25 | pass@1, pass@3 over 20 tasks with paired bootstrap 95% CIs |
| [12](lab-12-llm-apps/README.md) | LLM applications | Python | none mapped; optional [week8](https://github.com/mihail911/modern-software-dev-assignments/tree/master/week8) | correct /30 with CI, citation precision, correct refusals /5, dense vs hybrid |
| [13](lab-13-delivery-impact/README.md) | Delivery and impact | Python + GitHub Actions | F25 W9, F26 W8–9 (no assignment) | lead time and change-failure rate, agent PRs vs yours, 2 weeks |
| [14](lab-14-architecture-capstone/README.md) | Architecture and capstone | Python or C# | CS146S final project + OSS contribution | ADRs, mutation score, eval CI, security findings, 1 merged OSS PR |

Labs 03, 04, 05, 06 and 11 use this repo's own Claude Code setup (`.claude/agents/`,
`.claude/skills/`, `.claude/hooks/`, `.claude/settings.json`, `rules/`, `tools/`) as study
material. Read it; change it only on your own branch.

## Standing rules (every lab, from Brown Agentic Studio)

1. Commit the agent transcript of every AI-assisted session in the lab's `transcript/`.
2. Write `REFLECTION.md` (300 words) without AI help.
3. The agent's tests pass your review before its code does.

## Build and run

**Keys.** Copy `.env.example` to `.env` and fill in `ANTHROPIC_API_KEY` (and any lab-specific
key). `.env` is gitignored; never commit it, never paste it into a prompt or a transcript. In
CI, use repository secrets.

**Python labs** (from the lab folder):

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
pytest
```

**.NET labs** (08, 09, the Lab 07 C# variant; .NET SDK: current LTS):

```bash
dotnet new sln -n Lab
dotnet new web -n Service          # Lab 08; Lab 09 uses your legacy project
dotnet new xunit -n Service.Tests
dotnet sln add Service Service.Tests
dotnet add Service.Tests reference Service
dotnet build
dotnet test
```

`bin/`, `obj/`, `.venv/`, `build/`, `out/` and `BenchmarkDotNet.Artifacts/` are gitignored
(see `.gitignore`).

**Results.** Every lab ends with `RESULTS.md` holding its measurable-target table, the
model id, the date, and the hardware or service the numbers depend on.

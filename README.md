# AI-Assisted Software Development

Self-study course on using AI coding agents and LLMs to their full potential in programming and
software development, modelled on Stanford CS146S *The Modern Software Developer* (Mihail Eric),
with Cornell CS 6158, Berkeley CS294/194-196 *LLM Agents* and Brown *Agentic Studio* filling its
gaps. 14 units: how LLMs work, prompting and specs, coding-agent internals, tools and MCP
(including running MCP servers), context engineering, agentic workflows (including orchestrating
several agents on large projects), testing, review, legacy code, security, evals, LLM
applications, delivery, and architecture with a capstone. Code: **Python and C#**.

Course page: [Aula/COURSE.md](Aula/COURSE.md). Programme, unit × book map and bibliography:
[rules/99_course_program.md](rules/99_course_program.md). Books found / missing:
[Livros/BOOKS.md](Livros/BOOKS.md). Plan: [Map/class-plan.md](Map/class-plan.md).

## Structure

| Dir | Purpose |
|---|---|
| `Aula/` | `COURSE.md`, `_preamble.tex`, one Beamer deck per unit in `class-NN/` |
| `Labs/` | lab index and one `lab-NN-<slug>/` per unit (statement, then your code, transcripts, results) |
| `Listas/` | exercise lists; `lista-exam.tex` (LaTeX template, `\ifsolucoes` toggles blank list vs. key + rubric) |
| `Livros/` | books (gitignored) + `BOOKS.md` |
| `Monitoria/` | tutorial material |
| `Simulados/` | quiz MD files for `quiz.html` |
| `Resolucao/` | generated solutions |
| `Leituras/` | chapter extracts and `/speechify` narrations |
| `Map/` | Obsidian maps: `class-plan.md`, `books-index.md`, `study-guide.md` |
| `NotebookLM/` | prompts in `slides/`, `audio/`, `video/`; upload-ready originals in `sources/` (gitignored) |
| `Videos/` | one subdir per `/explainer` video (created on first use) |
| `rules/` | `00`, `01`–`14`, `99`: course rules; the rest are Efficient Token governance packs |
| `.claude/` | slash commands, skills, hooks, subagents, settings |
| `.agent/` | `plans/` (write before non-trivial changes), `notes/` (persisted findings, incl. `syllabus-research.md`) |
| `tools/` | Efficient Token tooling: `sync_rules.py`, `token_report.py`, `profile.py`, `detect_conventions.py`, `test_hooks.py` |

## Commands

| Command | Example |
|---|---|
| `/convert` | `/convert Livros/<book>.epub` — PDF/epub to Markdown |
| `/summarize` | `/summarize Aula/class-05/` |
| `/notes` | `/notes rules/05_context-engineering.md` — dense study notes for one unit |
| `/list-exercises` | `/list-exercises Listas/` |
| `/solution` | `/solution Listas/lista-1.md` |
| `/exam-gen` | `/exam-gen pass@k, bootstrap CIs, LLM-as-judge` — exam-style list + key & rubric (LaTeX); asks depth and level first |
| `/exam-grade` | `/exam-grade Listas/lista-1.tex Resolucao/my-answers.pdf` |
| `/exercise-plan` | `/exercise-plan legacy code, characterization tests` — real book exercises (number + page) |
| `/quiz-gen` | `/quiz-gen rules/10_security-agentic.md` |
| `/quiz-analyze` | `/quiz-analyze <paste results>` |
| `/study-map` | `/study-map .` |
| `/notebooklm` | `/notebooklm Aula/` — slide, audio and video prompts |
| `/speechify` | `/speechify rules/06_agentic-workflows.md` (`--split`, `--short`) |
| `/intake` | `/intake <new paper or post>` — front door for new material |
| `/explainer` | `/explainer the agent loop` — narrated Manim video; needs `SPEECHIFY_API_KEY` in `.env` |
| `/manim-kit` | `/manim-kit .` — shared drawing layer from `../Video explainer` |
| `/companion` | `/companion sampling temperature` — interactive page for one model, only on request |

`/lab`, `/lab-init` and `/lab-data` build **Python/Jupyter** projects only (useful for labs 01,
11, 12). The C# labs (08, 09 and the C# variant of 07) are built with the .NET SDK; see
[Labs/README.md](Labs/README.md).

## Labs

Statements and the index of measurable targets: [Labs/README.md](Labs/README.md).

- Python: `python -m venv .venv`, activate it, `pip install -r requirements.txt`, `pytest`.
- C#: .NET SDK (current LTS): `dotnet build`, `dotnet test`; mutation testing with `dotnet stryker`.
- API keys go in `.env` (template `.env.example`); never commit it. `bin/`, `obj/`, `.venv/` are gitignored.
- Every lab: commit the agent transcript, write a 300-word reflection without AI, and review the
  agent's tests before its code (Brown *Agentic Studio*).

## Using this repo's own Claude Code setup as a lab

The project ships Claude Code **commands** (`.claude/commands/`), **skills**
(`.claude/skills/*/SKILL.md`), **hooks** (`.claude/hooks/guard_context.py`,
`check_generated.py`, wired in `.claude/settings.json`), **subagents** (`.claude/agents/`:
`planner`, `implementer`, `reviewer`, `scout`, `security-reviewer`, …) and the **Efficient Token**
rule packs (`rules/core.md` compiled into `CLAUDE.md`/`AGENTS.md` by `tools/sync_rules.py`;
`rules/INDEX.md`, `rules/PROFILES.md`, `context.md`, `agents.md`, `model-routing.md`, …). Units
03–06 and 11 use them as live study material: agent anatomy (03), MCP and tool scoping (04),
context tiers, skills and hooks (05), planner/implementer/reviewer workflows (06), and token cost
as an eval metric (11). Start with `ls .claude .claude/* rules tools`; exercises are in
[Map/study-guide.md](Map/study-guide.md). Change the setup only on your own branch.

## Quizzes

1. `cd` into this directory
2. `python -m http.server`
3. Open `http://localhost:8000/quiz.html`
4. Pick a quiz MD file from `Simulados/`

## Obsidian

Open the project root as a vault; `Map/` holds the wiki-linked cross references.

## NotebookLM

1. In NotebookLM, confirm Settings → Output language = English.
2. Upload everything in `NotebookLM/sources/`.
3. Run `/notebooklm Aula/` to generate prompts.
4. Open each prompt file → Ctrl+A → Ctrl+C → paste into NotebookLM.

## Missing books

All six missing books are now on disk: Berryman & Ziegler, Jurafsky & Martin's SLP3 draft (2020 build),
*Software Engineering at Google*, Fowler's *Refactoring* 2nd ed. and Ousterhout 2nd ed. arrived on 2026-12-12;
Huyen, *AI Engineering* (2025), and the SLP3 draft of 12 Jan 2025 (with the LLM, alignment and RAG chapters)
arrived on 2026-12-14. Bibliography: `rules/99_course_program.md`.

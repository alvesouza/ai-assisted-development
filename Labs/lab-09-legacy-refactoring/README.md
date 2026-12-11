# Lab 09 - Debugging, refactoring and legacy code with an agent

> **Unit rule file** - `rules/09_legacy-refactoring.md`
> **Deck** - `Aula/class-09/class-09-legacy-refactoring.pdf`
> **Language** - C# (.NET legacy module, xUnit + Verify or approval-style snapshots); part (a) may use an OSS repo in any language
> **Model-course link** - none in CS146S (gap (b) in the syllabus). Method: SWE-bench https://arxiv.org/abs/2310.06770 and Feathers, *Working Effectively with Legacy Code*.

## Goal

(a) Measure how an agent fixes real bugs from the issue text alone, SWE-bench style, by
comparing with the fix that was actually merged. (b) Refactor a legacy .NET module with no
tests safely: pin its behaviour with characterization tests, break one dependency at a
seam, and only then let an agent refactor behind the tests.

## Setup

- Hardware: any laptop. OS: any, .NET SDK (current LTS), git.
- Agent: Claude Code or another; `ANTHROPIC_API_KEY` in `.env` if needed, never committed.
- Data (a): an open-source repo with a working test suite and closed issues linked to
  merged PRs. Data (b): a legacy C# module, for example an old .NET Framework-era class
  library you own, or an OSS project's oldest untested class, ported to build on current
  .NET. It should have at least one hard dependency (database, file system, `DateTime.Now`,
  static singleton).
- Cost: part (a) is three full agent runs on a real repo; cap each run's steps.

## Tasks

**(a) SWE-bench style.**
1. Pick 3 closed issues whose fix PR includes a test. For each, check out the parent
   commit of the fix (`git checkout <fix>^`).
2. Give the agent only the issue text. No hints from the PR.
3. Run the PR's test(s) against the agent's patch, then the full suite.
4. Compare the agent's diff with the merged diff: files touched, size, same root cause or
   a symptom patch.

**(b) Legacy module.**
5. Read the module without the agent first; write a one-page sketch of what it does
   (Feathers ch 16 "effect sketch" style).
6. Write characterization tests (Feathers ch 13): call the code, record what it does
   today, assert that, including odd behaviour. Use Verify snapshots or hand-written
   approvals. Measure line/branch coverage (`dotnet test --collect "XPlat Code Coverage"`).
7. Break one dependency at a seam (Feathers ch 4, ch 25: e.g. Extract Interface,
   Parameterize Constructor, or Extract and Override Call for `DateTime.Now`).
8. Let the agent refactor a monster method (Feathers ch 22) with the tests as the
   guardrail. Forbid edits to the characterization tests; check afterwards with `git diff`.
9. Run the tests after every agent step; record every red run and its cause.

## Measurable target

| Quantity | Value |
|---|---|
| (a) Issues where the PR's tests pass on the agent patch / 3 | measure it |
| (a) Agent patches matching the merged root cause / 3 | judge and justify |
| (b) Branch coverage of the module before / after characterization | measure it |
| (b) Cyclomatic complexity of the refactored method before / after | measure it (e.g. a Roslyn analyzer or IDE metrics) |
| (b) Characterization tests changed by the agent | count them (target 0) |
| (b) Red test runs during the refactor | count them |

## Deliverable

`Labs/lab-09-legacy-refactoring/`: `swe/` (per issue: issue text, agent diff, merged diff,
test output, comparison), `legacy/` (solution, characterization tests, snapshots, seam
change as its own commit), `RESULTS.md`, `transcript/`, `REFLECTION.md` (300 words,
without AI).

## Readings

- Feathers, *Working Effectively with Legacy Code*: ch 1–4 (Changing Software; Working with Feedback; Sensing and Separation; The Seam Model), ch 13 (I Need to Make a Change, but I Don't Know What Tests to Write), ch 16 (I Don't Understand the Code Well Enough to Change It), ch 22 (I Need to Change a Monster Method and I Can't Write Tests for It), ch 25 (Dependency-Breaking Techniques).
- Hunt & Thomas, *The Pragmatic Programmer*: ch 3 §18 Debugging; ch 6 §31 Programming by Coincidence, §33 Refactoring.
- Ford, Richards, Sadalage & Dehghani, *Software Architecture: The Hard Parts*: ch 4 (Architectural Decomposition), ch 5 (Component-Based Decomposition Patterns).
- SWE-bench https://arxiv.org/abs/2310.06770 · Agentless https://arxiv.org/abs/2407.01489 · OpenHands https://arxiv.org/abs/2407.16741
- Cornell CS 6158 code-translation papers, e.g. https://arxiv.org/abs/2412.08035
- Spotify, *From Migration Scripts to Agent Fleets* https://engineering.atspotify.com/2025/11/spotifys-background-coding-agent-part-1
- Verify (snapshot testing for .NET) https://github.com/VerifyTests/Verify

## Standing rules (Brown Agentic Studio)

- Commit the agent transcript of every AI-assisted session in `transcript/`.
- Write `REFLECTION.md` (300 words) without AI help.
- The agent's tests pass your review before its code does.

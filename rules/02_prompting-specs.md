# Unit 02 - Prompting and writing specifications

> **Class** - 02 (deck: Aula/class-02/class-02-prompting-specs.pdf; lab: Labs/lab-02-prompting-specs/)
> **Main book** - Hunt & Thomas, *The Pragmatic Programmer* (1st ed., 2000): ch 7 Before the Project (§36 The Requirements Pit, §39 The Specification Trap, §40 Circles and Arrows); ch 2 §13 Estimating
> **Other refs** - Berryman & Ziegler, *Prompt Engineering for LLMs* (2024) Ch. 4 Designing LLM Applications (converting the user's problem to the model domain), Ch. 5 Prompt Content (clarifying your question, few-shot prompting), Ch. 7 Taming the Model; Huyen, *AI Engineering: Building Applications with Foundation Models* (2025) Ch. 5 Prompt Engineering (in-context learning, system and user prompts, best practices, organizing and versioning prompts); Jurafsky & Martin, *Speech and Language Processing* (3rd ed. draft of 12 Jan 2025) Ch. 12 Model Alignment, Prompting, and In-Context Learning (§12.1 prompting, §12.4 chain-of-thought, §12.5 automatic prompt optimization); Biswas & Talukdar (2025) ch 7 Effective Agentic System Design Techniques (focused system prompts and instructions for agents); Anthropic prompt engineering docs <https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/overview>; OpenAI prompt engineering guide <https://platform.openai.com/docs/guides/prompt-engineering>; Prompting Guide <https://www.promptingguide.ai/techniques>; Mehta, *Specs Are the New Source Code* <https://blog.ravi-mehta.com/p/specs-are-the-new-source-code>; OpenSpec <https://openspec.dev>; *How OpenAI Uses Codex* <https://cdn.openai.com/pdf/6a2631dc-783e-479b-b1a4-af0cfbd38630/how-openai-uses-codex.pdf>
> **Model course** - Stanford CS146S F25 Wk 1 ("Power prompting for LLMs"; assignment *LLM Prompting Playground*); F26 Wk 2 ("Advanced prompting + agentic dev frameworks": RePPIT and spec-driven development)

---
## Learning goals

1. Write prompts with an explicit task, context, constraints, examples and output format, and
   explain what each part buys.
2. Decide when few-shot examples, step-by-step reasoning or extended thinking help, and when they
   only cost tokens.
3. Turn a vague request into a spec or PRD an agent can execute without asking questions:
   scope, non-goals, interfaces, acceptance criteria, examples.
4. Apply Hunt & Thomas's warnings (requirements pit, specification trap) to agent specs: specify
   behaviour and checks, not every line.
5. Log and classify spec ambiguities found during an agent run, and fold them back into the spec.

## Key concepts

**A prompt is a program with a fuzzy interpreter.** The model fills every gap you leave with the
most likely continuation, which is the average of its training data, not your intent. Each
unstated decision (language version, error handling, file layout, style) is a coin the model
flips for you.

**Anatomy of a strong prompt.**
- *Role / system prompt*: who the model is and the standing rules. Keep it focused (Biswas
  ch 7): one job, the constraints that always hold, nothing speculative.
- *Context*: the material the model needs, delimited (XML-style tags such as `<spec>`,
  `<code>`, `<error>` make boundaries unambiguous and let you refer to them).
- *Task*: one imperative sentence, then details. Say what to do, not only what to avoid.
- *Constraints*: versions, libraries allowed, performance or security limits, files not to touch.
- *Examples*: few-shot input→output pairs. They are the strongest format signal and also a
  strong content bias: vary them or the model copies their surface.
- *Output format*: schema, headings, "code only", or a JSON schema enforced by structured
  outputs (Unit 12) rather than prose pleading.
- *Explain why*: a constraint with its reason generalizes to cases you did not list.

**Reasoning.** Chain-of-thought ("think step by step", or a scratchpad tag) helps multi-step
reasoning and arithmetic; reasoning models do it internally with a token budget. It does not
help lookup-style tasks and adds latency and cost. Ask for the reasoning *before* the answer,
never after (post-hoc reasons are rationalizations).

**Prompt techniques catalogue** (Prompting Guide): zero-shot, few-shot, chain-of-thought,
self-consistency (sample several, vote), prompt chaining (split into stages with checked
intermediate outputs), ReAct (reason + act with tools; Unit 03), reflection (Unit 06).

**From prompt to spec.** For anything larger than one function the unit of instruction is a
*spec*. Mehta's argument: when code is cheap to generate, the spec is the durable artefact you
review, version and regenerate from. A spec an agent can execute has:
1. Problem and users (one paragraph).
2. Scope and **non-goals** (what not to build is where agents over-build).
3. Interfaces: CLI flags, function signatures, file formats, error messages, exit codes.
4. Behaviour as **acceptance criteria**, ideally Given/When/Then, each one testable.
5. Worked examples (input → exact output), including edge cases and errors.
6. Constraints: language/runtime version, dependencies allowed, performance bounds.
7. Open questions, explicitly marked, so the agent asks instead of guessing.

**Spec-driven workflows.** OpenSpec and CS146S F26's RePPIT (Research, Propose, Plan,
Implement, Test) separate *deciding* from *doing*: the agent researches the codebase, proposes a
change as a written spec/diff of the spec, you approve, then it plans and implements, and tests
close the loop. This is the same research → plan → implement shape as Unit 06.

**The Requirements Pit (§36).** Requirements are dug out, not gathered: users state solutions
("a dropdown"), not needs. Ask "why" until you reach the policy behind the request, and record
policy separately from the current implementation of it.

**The Specification Trap (§39).** No spec captures everything; past a point, more detail makes
the spec brittle and slower than writing the code. For agents: specify observable behaviour and
the checks that verify it; leave internal structure to review and to your rule files.

**Circles and Arrows (§40).** Formal notations are tools, not goals; use a diagram or table only
when it removes ambiguity. For agents, a table of example inputs and outputs usually beats prose.

**Estimating (§13).** Choose units that convey accuracy (days vs weeks), break the problem into
pieces with known rates, and track estimates against actuals. With agents, estimate in
*iterations to green* and *review time*, and record actuals per lab.

## Common pitfalls

- Prompting by negation only ("don't use globals") with no positive instruction.
- Examples that all share an irrelevant feature (same length, same names), which the model copies.
- Asking for JSON in prose and parsing free text, instead of using structured outputs.
- Specs with no non-goals: the agent adds config systems, CLIs and abstractions nobody asked for.
- Acceptance criteria that cannot fail ("handles errors gracefully").
- Fixing an ambiguity in the chat instead of in the spec file, so the next run repeats it.
- Pressure language (`CRITICAL`, `YOU MUST`) that makes current models over-apply a rule
  (`rules/agents.md` #21).

## Code patterns

Delimited prompt with an explicit output contract:

```python
PROMPT = """<spec>
{spec}
</spec>
<code path="{path}">
{code}
</code>
Task: list every acceptance criterion in <spec> that <code> does not satisfy.
Output: a Markdown table | criterion id | status (met/unmet/unclear) | evidence (line) |.
If a criterion is ambiguous, mark it "unclear" and say what is missing; do not guess."""
```

Acceptance criteria as executable examples (the spec's table becomes the test):

```python
import pytest, subprocess

CASES = [  # (argv, expected stdout, expected exit code) copied from spec section 5
    (["wc2", "--lines", "tests/data/three.txt"], "3\n", 0),
    (["wc2", "--lines", "missing.txt"], "", 2),
]

@pytest.mark.parametrize("argv,out,code", CASES)
def test_spec_examples(argv, out, code):
    r = subprocess.run(argv, capture_output=True, text=True)
    assert (r.stdout, r.returncode) == (out, code)
```

Ambiguity log entry (Lab 02): `| # | spec section | what the agent did | what I meant | fix to spec |`.

## Self-check questions

1. Which part of a prompt most strongly controls output format, and what is its side effect?
2. Give one task where chain-of-thought helps and one where it only adds cost.
3. Rewrite "the tool should handle bad input gracefully" as two testable acceptance criteria.
4. How does the Specification Trap (§39) change what you put in an agent spec?
5. Why should non-goals be explicit when the implementer is an agent?
6. In RePPIT, what is reviewed before any code exists, and why is that cheaper?
7. You found the same ambiguity in three agent runs. Where should the fix live?

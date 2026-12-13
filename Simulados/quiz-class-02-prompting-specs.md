---
quiz: "Class 02 — Prompting and Writing Specifications: concepts"
tags:
  prompt-anatomy: "Prompt anatomy and techniques"
  specs: "Specs, non-goals and acceptance criteria"
  spec-workflow: "Requirements, RePPIT and ambiguity"
---

## prompt-anatomy

Q: Which part of a prompt is the strongest signal for the format of the output, and what side effect does it carry?
- The role prompt, which fixes the format through domain vocabulary but adds no knowledge of the task
- The task sentence, which fixes the format through its main verb but makes the model drop constraints
- Few-shot examples, which fix the format best but also make the model copy their surface features
- The delimiting tags, which fix the format through their names but stop the model quoting the context
<!-- YW5zOjI= -->
> Few-shot input-to-output pairs are the strongest format signal and also a strong content bias: if all examples share an irrelevant feature (same length, same names), the model copies it, so vary them. A role prompt sets vocabulary and priorities, but the deck's caution about it is that it adds no knowledge, not that it controls format.
> Ref: rules/02_prompting-specs.md, Key concepts (Anatomy of a strong prompt) and Common pitfalls; Aula/class-02 deck, techniques table; Berryman & Ziegler, *Prompt Engineering for LLMs* (2024), Ch. 5 Prompt Content ("Few-Shot Prompting": drawbacks 2 and 3, bias toward the examples and spurious patterns)

Q: Why does stating the reason behind a constraint ("money is Decimal because a wrong charge costs a refund") improve how a model follows it?
- The model generalizes from the stated intent to cases that the listed rules never covered
- The reason makes the prompt longer, and longer prompts are followed more carefully by design
- The reason is written into the model's weights, so later sessions obey it without being told
- The reason lets the provider cache that constraint apart from the rest of the prompt text
<!-- YW5zOjA= -->
> A constraint with its reason generalizes to cases you did not list: the model can infer what the rule is for. Length is not the mechanism; emphatic or padded instructions (ALL-CAPS, "YOU MUST") can even over-steer current models. Nothing in a prompt changes the weights.
> Ref: rules/02_prompting-specs.md, Key concepts (Anatomy of a strong prompt: explain why); Biswas & Talukdar (2025) ch 7 Effective Agentic System Design Techniques

Q: A program consumes a model's code-review findings through a structured-output JSON schema. What does the schema guarantee?
- The correctness of every value, since the model cannot emit a field that fails the validator
- The truth of each finding, since the schema forces the model to quote the line it refers to
- Nothing reliable, since the model may return free prose whenever the schema is hard to meet
- The shape of the answer, with its field names and types, but not that the values are correct
<!-- YW5zOjM= -->
> Structured outputs fix the shape; tests and your own checks fix the meaning. A field called `line` will be a string, but whether that line exists in the diff is your check, not the model's. "Schema-valid is not correct" is the watch-out in the deck's technique table.
> Ref: rules/02_prompting-specs.md, Key concepts (Anatomy of a strong prompt: output format); Aula/class-02 deck, "Summary" and structured-output worked example

Q: For which task is asking the model for explicit step-by-step reasoning most likely to pay for its extra latency and tokens?
- Returning the value of one configuration key that is pasted verbatim in the prompt
- Planning a multi-step refactor and then debugging the failing test that it causes
- Converting a list of dates written in one fixed format into the ISO 8601 format
- Looking up the name of a standard-library module that sorts a list of numbers
<!-- YW5zOjE= -->
> Chain-of-thought helps multi-step reasoning, planning and debugging; it does not help lookup-style tasks and only adds latency and cost there. Current models think natively, so the deck suggests raising `effort` rather than writing "think step by step", and reasoning must come before the answer, never after.
> Ref: rules/02_prompting-specs.md, Key concepts (Reasoning); Aula/class-02 deck, techniques table

## specs

Q: Why should a spec list its non-goals explicitly when the implementer is a coding agent?
- They make the spec shorter, so the agent spends fewer tokens reading the requirements
- They tell the agent what to skip, since unstated scope is where agents add unrequested features
- They replace the acceptance criteria, since a list of exclusions already defines the behaviour
- They let the agent choose its own architecture, since anything not excluded is up to the agent
<!-- YW5zOjE= -->
> What not to build is where agents over-build: with no non-goals they add config systems, CLIs and abstractions nobody asked for. Non-goals do not replace acceptance criteria; a spec needs both scope and testable behaviour.
> Ref: rules/02_prompting-specs.md, Key concepts (From prompt to spec) and Common pitfalls; Aula/class-02 deck, spec skeleton

Q: A spec says "the tool should handle bad input gracefully." Which rewrite is a usable acceptance criterion for an agent?
- Given any bad input, the tool behaves sensibly and never shows the user a confusing message
- Given a malformed file, the tool recovers in a robust way that a reviewer would find acceptable
- Given unusual arguments, the tool stays fast and clean, as the project style guide describes it
- Given a missing file, the tool exits with code 3, writes to stderr, and prints nothing to stdout
<!-- YW5zOjM= -->
> An acceptance criterion must be able to fail: it needs a fixture, an exit code, an output or a number, so it converts directly into a test (Given/When/Then). "Sensibly", "robust" and "fast and clean" are the pitfall of criteria that cannot fail.
> Ref: rules/02_prompting-specs.md, Key concepts (From prompt to spec, item 4) and Common pitfalls; Aula/class-02 deck, csvstat spec example

Q: Applying Hunt and Thomas's Specification Trap to a spec handed to an agent, what should the spec concentrate on?
- Observable behaviour and the checks that verify it, leaving internal structure to review and rules
- Every class, method and loop in advance, so the agent never has to make an internal design choice
- Only a one-line goal, since any added detail makes a spec brittle and slower than writing the code
- A formal diagram of every module, since a formal notation removes all ambiguity for the agent
<!-- YW5zOjA= -->
> No spec captures everything, and past a point more detail makes it brittle. For agents: specify observable behaviour and the checks that verify it; leave internal structure to review and rule files. A one-line goal overshoots the other way, leaving every gap to the model's most likely guess; the formal-diagram option runs into Circles and Arrows, which treats notation as a tool, not a goal.
> Ref: rules/02_prompting-specs.md, Key concepts (The Specification Trap; Circles and Arrows); Hunt & Thomas, *The Pragmatic Programmer* (1st ed., 2000), ch 7 Before the Project, §39 The Specification Trap

## spec-workflow

Q: A user asks for "a dropdown to pick the region on the report page." Following the Requirements Pit, what is the right first move?
- Build the dropdown exactly as described, since the user knows the requirement better than anyone
- Write a formal diagram of the report page, since notation is the fastest way to remove ambiguity
- Ask why until you reach the underlying policy, and record that policy apart from the mechanism
- Ask the agent to guess the most likely intent, since its training data covers most report pages
<!-- YW5zOjI= -->
> Requirements are dug out, not gathered: users state solutions ("a dropdown"), not needs. Ask "why" until you reach the policy behind the request and record policy separately from its current implementation. Building it as stated takes the surface solution for the requirement; letting the model guess fills the gap with the average of its training data, not your intent.
> Ref: rules/02_prompting-specs.md, Key concepts (The Requirements Pit); Hunt & Thomas, *The Pragmatic Programmer* (1st ed., 2000), ch 7 Before the Project, §36 The Requirements Pit

Q: In a RePPIT workflow (Research, Propose, Plan, Implement, Test), where does the key human review happen, and why is it placed there?
- After Test, since only a passing suite shows whether the agent understood the request at all
- During Implement, since watching each edit is the only way to stop the agent going off track
- After Research, since the agent's notes on the codebase decide every choice that comes later
- On the proposal and plan, before any code, since a misunderstanding is cheapest to fix there
<!-- YW5zOjM= -->
> RePPIT separates deciding from doing: the agent researches, proposes a change as a written spec, you approve, then it plans and implements and tests close the loop. The cheapest place to catch a misunderstanding is the plan, not the diff. Reviewing only after tests is tempting, but tests only check what was specified; a misread requirement can still pass them.
> Ref: rules/02_prompting-specs.md, Key concepts (Spec-driven workflows); Aula/class-02 deck, RePPIT frames

Q: You find that the same spec ambiguity caused a wrong guess in three separate agent runs. Where should the fix go?
- Into the spec file itself, so every later session and agent starts from the corrected intent
- Into the chat of the next session, since the agent will remember the answer from then onward
- Into a stronger system prompt line in capitals, so the model cannot overlook the instruction
- Into a code comment near the bug, since the agent reads the code before it reads the spec
<!-- YW5zOjA= -->
> Answers go into the spec file, not only the chat; fixing an ambiguity in the chat is a listed pitfall, because the next session loses it and repeats the guess. ALL-CAPS pressure language makes current models over-apply rules and still leaves the spec ambiguous.
> Ref: rules/02_prompting-specs.md, Common pitfalls and Self-check question 7; Aula/class-02 deck, plan-first prompt frame

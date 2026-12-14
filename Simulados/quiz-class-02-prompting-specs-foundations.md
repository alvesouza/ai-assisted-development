---
quiz: "Class 02 — Prompting and Writing Specifications: foundations"
tags:
  foundations: "Foundations: the problem, what solved means, and how we know"
  formal-setup: "Formal definition of the problem"
  conditions: "Correctness and acceptance conditions"
  assumptions: "Working assumptions and what each one buys"
  formal-results: "How results are stated formally"
  empirics: "How results are measured and tested"
---

## foundations

Q: The course treats a prompt as a program run by a fuzzy interpreter: every decision the prompt leaves open is filled with the model's most likely continuation. Under that view, what is the task of writing a spec, and when is it done?
- Make the model fully understand the intent (goals, users, context, history), so it shares your judgement; done when the model says it has no more questions
- Prescribe the internal structure of the code (classes, functions, loops), so nothing is left to chance; done when every line has a matching sentence
- Find the role prompt that unlocks the model's best output (a senior expert persona); done when the code that comes back reads as professional
- Close the decisions that matter (scope, interface, constraints, checks) so any output that meets them is acceptable; done when its acceptance criteria can be run
<!-- YW5zOjM= -->
> Unstated decisions are coins the model flips for you, and the result answers a different question without failing loudly. A spec closes the decisions that matter and states the checks that decide success. Prescribing every line is the Specification Trap; a model saying it has no questions or a polished-looking result is not a check; a role adds vocabulary, not knowledge.
> Ref: rules/02_prompting-specs.md, Key concepts (A prompt is a program with a fuzzy interpreter; From prompt to spec); Aula/class-02 deck, "Every unstated decision is a coin the model flips for you" and "Definition 4: acceptable outputs and ambiguity"

Q: During an agent run on a spec, the agent guesses how to treat thousands separators, which the spec leaves open, and you correct it in the chat. Where should the correction live, and why?
- In the chat only, since the agent keeps the answer in memory for every later session that works on the same spec and repository
- In the spec file, since the spec drives many runs and agents, while a fix given only in the chat is lost when that session ends
- In the test code only, since a test that fails on the wrong guess is enough to steer every later run without changing the spec text
- In the system prompt as a `CRITICAL` rule, since pressure language guarantees the model applies it on every later run it makes
<!-- YW5zOjE= -->
> A prompt lives for one call; the spec lives in the repo and is the durable artefact many calls and agents read. Answers to ambiguities go back into the spec (the deck's "Open questions" section exists for this), otherwise the next run repeats the guess. Tests without the spec text leave the intent unstated; pressure language makes current models over-apply rules.
> Ref: rules/02_prompting-specs.md, Common pitfalls; Aula/class-02 deck, "Proposition 1: out of the window, out of play" and "Misconception 2: “the agent will remember”"

## formal-setup

Q: Which list matches the minimal spec skeleton an agent can execute without asking questions?
- Problem, class diagram, database schema, functions with their bodies, coding style rules, deployment steps, owner
- Goals, user stories without criteria, libraries chosen, internal module layout, estimated hours, a list of sign-offs
- Problem, goals, an implementation plan line by line, performance hopes, preferred names, a backlog of future features
- Problem and users, goals and non-goals, interface, behaviour as examples, acceptance criteria, constraints, open questions
<!-- YW5zOjM= -->
> The skeleton names what to build and what not to build (non-goals stop agent over-building), the interface (flags, signatures, exit codes), behaviour as worked examples, criteria each convertible to a test, constraints, and open questions marked so the agent asks instead of guessing. Bodies, line-by-line plans and module layouts over-specify the inside and under-specify the checks.
> Ref: rules/02_prompting-specs.md, Key concepts (From prompt to spec); Aula/class-02 deck, "Definition 2: specification"

Q: Which pairing of a prompt part with what it buys is correct?
- Few-shot examples: they add knowledge the model lacks, and their surface features (names, length) do not leak into the output
- Delimiters such as `<spec>` and `<code>`: they make the boundaries unambiguous and let the task refer to each block by name
- A role prompt: it adds domain knowledge the model never learned, so a "senior DBA" role fills the gaps in its SQL training
- Negative-only constraints ("don't use globals"): the most reliable form, since they leave the model free to pick the alternative
<!-- YW5zOjE= -->
> Each part of the prompt anatomy buys something specific. Delimiters mark boundaries and give names to refer to. Examples are the strongest format signal but also a content bias: the model copies their surface, so vary them. A role sets vocabulary and priorities but adds no knowledge. Negative-only instructions without the positive alternative are a listed pitfall.
> Ref: rules/02_prompting-specs.md, Key concepts (Anatomy of a strong prompt); Aula/class-02 deck, "Component 1: role / system prompt" and "Component 2: context and delimiters"; Huyen, *AI Engineering* (2025), Ch. 5 Prompt Engineering (system prompt and user prompt; best practices)

## conditions

Q: An acceptance criterion is admissible only if it can fail: a run of the tool either meets it or does not. Which criterion for a CLI tool `csvstat` meets that condition?
- "csvstat handles errors gracefully and reports any problem it meets to the user in a clear and friendly way"
- "csvstat is fast on large files, stays light on memory and behaves the same way on every supported platform"
- "Given a missing input file, csvstat exits with code 3, prints nothing on stdout and a message on stderr"
- "csvstat follows clean-code principles, so the next developer can read it and extend it without any trouble"
<!-- YW5zOjI= -->
> A testable criterion names an input, an observable output and a value: exit code, stream contents, a fixture. That is what lets it become a test before the agent writes code. "Gracefully", "fast" and "clean" cannot fail as stated; the fix is a number, a fixture or a command.
> Ref: rules/02_prompting-specs.md, Common pitfalls; Aula/class-02 deck, "Definition 3: acceptance criterion" and "Code 4: acceptance criteria become tests (C#, xUnit)"

Q: A program consumes the model's answer, so the prompt uses structured outputs with a JSON schema. Which further condition must still be checked before the answer is accepted?
- That the JSON parses at all, since structured outputs only lower the rate of syntax errors without ever removing them
- That the model reasoned step by step first, since schema-valid output given without visible reasoning is not accepted
- That the field values are right, since a schema guarantees the shape and the types, not that the content meets the spec
- That the keys come back in the order the schema lists them, since consumers reject any reordered object as invalid
<!-- YW5zOjI= -->
> Structured outputs replace "please answer in JSON" pleading with an enforced shape, so parsing is no longer the risk. What the schema cannot check is whether the values are correct: "schema-valid is not correct; still validate values". Visible reasoning and key order are not acceptance conditions.
> Ref: rules/02_prompting-specs.md, Key concepts (Anatomy of a strong prompt: output format); Aula/class-02 deck, "Proposition 2: a schema guarantees shape, not correctness" and "Component 6: the output contract"; Huyen, *AI Engineering* (2025), Ch. 2 Understanding Foundation Models (structured outputs)

## assumptions

Q: Hunt and Thomas's Specification Trap warns against an assumption common in agent specs. Which assumption, and what does the course put in its place?
- That more detail always helps; past a point it makes the spec brittle, so specify observable behaviour and its checks
- That examples help; they never do, so replace each table of examples with a formal notation for every behaviour
- That non-goals help; they invite over-building, so list only goals and let the agent infer where the scope ends
- That users know their needs; they do, so record the mechanism they ask for (a dropdown) as the requirement itself
<!-- YW5zOjA= -->
> No spec captures everything, and beyond a point more detail is slower and more brittle than code. The course's answer: specify behaviour and checks, and leave internal structure to review and rule files. The other options invert the course: example tables usually beat prose, non-goals are where agents over-build, and the Requirements Pit says users state solutions, not needs.
> Ref: rules/02_prompting-specs.md, Key concepts (The Specification Trap; The Requirements Pit); Aula/class-02 deck, "The Specification Trap (Hunt & Thomas §39, p. 217)" and "Misconception 1: “more detail is always safer”"

Q: A team adds "think step by step" to every prompt. What does explicit reasoning buy, and in which case does it only add cost?
- Accuracy on lookup tasks such as recalling an API name; on multi-step logic it only adds latency and tokens for no gain
- Accuracy on multi-step logic, planning and debugging; on lookup tasks it only adds latency and tokens for no gain
- Determinism of the answer at any temperature; on short tasks it only adds latency, since the answer is already fixed
- Knowledge the model was missing; on tasks with examples it only adds cost, since the examples already hold the facts
<!-- YW5zOjE= -->
> Reasoning pays on tasks with several dependent steps and does nothing for recall. It also has an order condition: reasoning asked for after the answer is a rationalization. Current models reason natively, so raising `effort` replaces the phrase. It never makes output deterministic and never adds knowledge.
> Ref: rules/02_prompting-specs.md, Key concepts (Reasoning); Aula/class-02 deck, "Explicit reasoning: when it pays"; Jurafsky & Martin, *Speech and Language Processing* (3rd ed. draft, 2025), Ch. 12 Model Alignment, Prompting, and In-Context Learning (§12.4 chain-of-thought)

## formal-results

Q: A spec says "`--cols x` where x is absent: exit 2". Which Given/When/Then statement keeps its hypothesis and its conclusion intact?
- "Given a CSV with no column x, when csvstat runs with any flags at all, then it exits with code 2"
- "Given that csvstat exits with code 2, when column x is absent, then `--cols x` was passed"
- "Given a CSV with no column x, when csvstat runs with `--cols x`, then it exits with code 2"
- "Given `--cols x` on any CSV file, when csvstat runs, then it handles the missing column gracefully"
<!-- YW5zOjI= -->
> A criterion is a conditional: the Given and When fix the hypothesis (state and action), the Then fixes an observable conclusion. Dropping `--cols x` widens the hypothesis and makes the claim false for normal runs; swapping Given and Then reverses the implication; "gracefully" removes the testable conclusion.
> Ref: rules/02_prompting-specs.md, Key concepts (From prompt to spec, item 4); Aula/class-02 deck, "Given/When/Then as a contract" and "Definition 3: acceptance criterion"

Q: A model answers a question correctly with probability $p$ per sample. Three independent samples are drawn and the majority answer is returned (binary right/wrong outcome). Which statement of the result is correct and complete?
- The majority is right with probability $M_3(p)=3p^2-2p^3$, and $M_3(p)>p$ for every $p\in(0,1)$, so voting always helps
- The majority is right with probability $M_3(p)=p^3$, and $M_3(p)<p$ for every $p\in(0,1)$, so voting never helps at all
- The majority is right with probability $M_3(p)=3p^2-2p^3$, and $M_3(p)>p$ iff $p<\tfrac12$, so voting rescues weak models
- The majority is right with probability $M_3(p)=3p^2-2p^3$, and $M_3(p)-p=p(2p-1)(1-p)$, so voting helps iff $p>\tfrac12$
<!-- YW5zOjM= -->
> With $X\sim\mathrm{Binomial}(3,p)$ correct samples, the majority is right iff $X\ge2$: $M_3(p)=3p^2(1-p)+p^3=3p^2-2p^3$ (not $p^3$, which needs all three right). Then $M_3(p)-p=p(2p-1)(1-p)$; on $(0,1)$ the factors $p$ and $1-p$ are positive, so the sign is that of $2p-1$: voting amplifies whichever answer is more likely and hurts below one half. The hypotheses matter: samples share the prompt and the model, so errors are correlated, and answers with several wrong values are not binary. For code, run the tests on each sample instead of voting.
> Ref: rules/02_prompting-specs.md, Key concepts (Prompt techniques catalogue); Aula/class-02 deck, "Proposition 4: majority voting helps only above one half", "Proposition 4: proof, step 2, and the general case" and "Worked example 5: steps, answer and interpretation"

## empirics

Q: Lab 02 builds a tool from a spec alone, logs the agent's questions and guesses, revises the spec, then rebuilds from scratch and compares acceptance tests passed. Why rebuild from scratch rather than patch the first build?
- So that the change in tests passed can be credited to the revised spec, not to fixes carried over from the first build's session
- So that the agent learns from the first build's mistakes, which it remembers across sessions and uses on the second build
- So that the second build gets a larger token budget than the first, since budget is what the comparison is meant to measure
- So that the test suite can be rewritten for the second build, since the first build showed which criteria the agent could pass
<!-- YW5zOjA= -->
> The comparison is an experiment on the spec: everything else (model, tests, tool) is held fixed and only the spec changes, so the difference in acceptance tests passed measures the spec revision. Patching would mix in chat corrections. Agents do not remember across sessions, and changing the tests between builds would destroy the comparison.
> Ref: rules/02_prompting-specs.md, Learning goal 5; Aula/class-02 deck, "Measuring a spec (Lab 02)" and "The spec loop: ambiguities flow back into the spec"

Q: An engineer tunes a prompt on one example until it passes. Which measurement practice guards against over-fitting the prompt?
- Keep 5 to 10 cases and re-run all of them on every change, judging each change by its effect on the whole set
- Keep the one failing case and re-run it after each change, since a prompt that passes the hardest case passes the others
- Keep tuning until the example passes three runs in a row, since three passes in a row show the prompt no longer varies
- Keep only the cases that pass and drop those that fail, since failing cases measure the model rather than the prompt
<!-- YW5zOjA= -->
> A prompt tuned to one case can break others, and one case says nothing about the rest. The guard is a small fixed set re-run on every change, the seed of the eval sets of Class 11. Three passes on one case still tests one case; dropping failures is selection that inflates the measured rate.
> Ref: rules/02_prompting-specs.md, Common pitfalls; Aula/class-02 deck, "Misconception 3: “it passed, so the prompt works”" and "Threats to an A/B prompt comparison"

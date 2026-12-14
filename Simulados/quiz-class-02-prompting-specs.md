---
quiz: "Class 02 — Prompting and Writing Specifications: concepts"
tags:
  foundations: "Foundations: acceptable outputs, pass rates and reasoning order"
  prompt-anatomy: "Prompt anatomy and techniques"
  spec-workflow: "Specs, requirements, RePPIT and tests"
  measurement: "Measuring a prompt change"
---

## foundations

Q: For a spec $S$ with acceptance criteria $a_1,\dots,a_q$, let $\mathrm{Acc}(S)$ be the set of outputs that pass every $a_i$. An ambiguity is a pair of outputs $y,y'\in\mathrm{Acc}(S)$ that differ on something you care about. Where does the defect lie, and what fixes it?
- In the model, which misread the spec; re-run the agent at a higher `effort` until it returns the output $y$ you had in mind
- In the sampling, which picked between $y$ and $y'$; run the agent $n$ times and keep the output the majority of runs agree on
- In the spec, which admits both; add a criterion, an example or a non-goal that removes the unwanted one from $\mathrm{Acc}(S)$
- In the tests, which are too few; add a test against the unwanted output $y'$ and leave the text of the spec exactly as it is
<!-- YW5zOjI= -->
> The spec is done when every output in $\mathrm{Acc}(S)$ is one you would accept. If two acceptable outputs differ on something that matters, the spec admitted both: the defect is in $S$, not in the model. The fix is text that removes one of them (a criterion, a worked example, a non-goal), written into the spec so tests and later sessions inherit it. More effort or a vote only changes which admitted output you get; a test without the spec text leaves the intent unstated for the next reader.
> Ref: rules/02_prompting-specs.md, Key concepts (A prompt is a program with a fuzzy interpreter; From prompt to spec); Aula/class-02 deck, "Definition 4: acceptable outputs and ambiguity" and "The spec loop: ambiguities flow back into the spec"

Q: Fix a task distribution $\mathcal{T}$ and a model with weights $\theta$. The pass rate $\pi(P)$ of a prompt template $P$ is the probability that a sampled output passes the task's acceptance criteria, taken over both the task drawn and the sample drawn. Prompt A was measured last month; prompt B is measured today on the same tasks and scores higher. What does the claim "B is better than A" require?
- Both arms run together on the same tasks, tests and pinned model id, since $\pi$ depends on $\theta$ as well as on $P$
- Nothing more, since $\pi$ is a property of the prompt alone and the same tasks were used in both measurements of it
- A larger task set only, since $\pi$ depends on $\mathcal{T}$, while a model update leaves the ranking of prompts unchanged
- One more run of B only, since $\pi$ is fixed once $P$ is fixed and a second sample just confirms the first value of it
<!-- YW5zOjA= -->
> "B is better" means $\pi(B)>\pi(A)$ on *this* $\mathcal{T}$ and *this* $\theta$. A provider update changes $\pi(P)$ with no change to $P$, so today's B against last month's A mixes a prompt effect with a model effect. Pin the model id, record the date and re-run both arms together. There are two sources of randomness (task and sample), which is why one run never fixes $\pi$.
> Ref: rules/02_prompting-specs.md, Common pitfalls; Aula/class-02 deck, "Definition 6: pass rate of a prompt" and "Threats to an A/B prompt comparison"; Huyen, *AI Engineering* (2025), Ch. 5 Prompt Engineering (versioning prompts)

Q: In causal decoding each output token is drawn from $p_\theta(y_i\mid x,y_{<i})$, where $x$ is the rendered prompt. A prompt asks for the code first and says "explain your reasoning after the code", so the answer tokens $y_{1:a}$ come before the explanation tokens $y_{a+1:b}$. What follows?
- The explanation improves the answer, since the model revises $y_{1:a}$ once the reasoning tokens $y_{a+1:b}$ are written
- The explanation is a faithful trace, since $y_{a+1:b}$ is conditioned on $y_{1:a}$ and so records how the code was chosen
- The order does not matter, since the model plans the whole output $y_{1:b}$ before it emits the very first token $y_1$
- The answer's distribution does not depend on the explanation, since no $y_i$ with $i\le a$ conditions on $y_{a+1:b}$
<!-- YW5zOjM= -->
> For $i\le a$ the conditioning set $x,y_{<i}$ contains no token with index above $a$ (the causal mask: no look-ahead). So the answer is fixed before the first explanation token exists, and what follows is a rationalization of a choice already made, not its cause. Being conditioned on the answer makes the explanation consistent with it, not a record of how it was produced. Ask for reasoning *before* the answer, or let the model think natively (raise `effort`).
> Ref: rules/02_prompting-specs.md, Key concepts (Reasoning); Aula/class-02 deck, "Proposition 3: reasons written after the answer did not produce it" and "Worked example 4: the problems, component by component"; Jurafsky & Martin, *Speech and Language Processing* (3rd ed. draft, 2025), Ch. 12 Model Alignment, Prompting, and In-Context Learning (§12.4 chain-of-thought)

## prompt-anatomy

Q: Which part of a prompt is the strongest signal for the format of the output, and what side effect does it carry?
- The role prompt, which fixes the format through domain vocabulary but adds no knowledge of the task
- Few-shot examples, which fix the format best but also make the model copy their surface features
- The task sentence, which fixes the format through its main verb but makes the model drop constraints
- The delimiting tags, which fix the format through their names but stop the model quoting the context
<!-- YW5zOjE= -->
> Few-shot input-to-output pairs are the strongest format signal and also a strong content bias: the model cannot tell which shared features are intended, so if every example has level `ERROR` and a two-word message, "level is always ERROR" fits as well as "level is a field". Vary every feature you do not want copied and include a failure case. A role prompt sets vocabulary and priorities, but the deck's caution about it is that it adds no knowledge, not that it controls format.
> Ref: rules/02_prompting-specs.md, Key concepts (Anatomy of a strong prompt) and Common pitfalls; Aula/class-02 deck, "Component 5: examples are conditioning, on every feature" and "Prompt techniques catalogue (Prompting Guide)"; Huyen, *AI Engineering* (2025), Ch. 5 Prompt Engineering (in-context learning); Berryman & Ziegler, *Prompt Engineering for LLMs* (2024), Ch. 5 Prompt Content ("Few-Shot Prompting": drawbacks 2 and 3, bias toward the examples and spurious patterns)

Q: Why does stating the reason behind a constraint ("money is Decimal because a wrong charge costs a refund") improve how a model follows it?
- The model generalizes from the stated intent to cases that the listed rules never covered
- The reason makes the prompt longer, and longer prompts are followed more carefully by design
- The reason is written into the model's weights, so later sessions obey it without being told
- The reason lets the provider cache that constraint apart from the rest of the prompt text
<!-- YW5zOjA= -->
> The reason is text the model conditions on: for a case the rules did not list, the continuation that fits "wrong amounts are costly" is to report it, while a bare rule list gives no basis for the unlisted case. The deck presents this as a mechanism sketch, not a theorem, and asks you to test it. Length is not the mechanism; emphatic or padded instructions (ALL-CAPS, "YOU MUST") can even over-steer current models. Nothing in a prompt changes the weights.
> Ref: rules/02_prompting-specs.md, Key concepts (Anatomy of a strong prompt: explain why); Aula/class-02 deck, "Component 3: the task, with its reason" and "Code 1: a structured code-review prompt"; Biswas & Talukdar (2025) ch 7 Effective Agentic System Design Techniques

## spec-workflow

Q: Why should a spec list its non-goals explicitly when the implementer is a coding agent?
- They make the spec shorter, so the agent spends fewer tokens reading the requirements
- They replace the acceptance criteria, since a list of exclusions already defines the behaviour
- They tell the agent what to skip, since unstated scope is where agents add unrequested features
- They let the agent choose its own architecture, since anything not excluded is up to the agent
<!-- YW5zOjI= -->
> What not to build is where agents over-build: with no non-goals they add config systems, CLIs and abstractions nobody asked for. In the `durcalc` worked example the non-goals (fractions, days, negative durations, locale words, a library API) close decisions that "something like Go's" would have left open. Non-goals do not replace acceptance criteria; a spec needs both scope and testable behaviour.
> Ref: rules/02_prompting-specs.md, Key concepts (From prompt to spec) and Common pitfalls; Aula/class-02 deck, "Worked example 2: the spec, sections 1–3" and "Misconception 1: “more detail is always safer”"

Q: A user asks for "a dropdown to pick the region on the report page." Following the Requirements Pit, what is the right first move?
- Build the dropdown exactly as described, since the user knows the requirement better than anyone
- Write a formal diagram of the report page, since notation is the fastest way to remove ambiguity
- Ask the agent to guess the most likely intent, since its training data covers most report pages
- Ask why until you reach the underlying policy, and record that policy apart from the mechanism
<!-- YW5zOjM= -->
> Requirements are dug out, not gathered: users state solutions ("a dropdown"), not needs. Ask "why" until you reach the policy behind the request and record policy separately from its current implementation. An agent implements literally: building it as stated takes the surface solution for the requirement, and letting the model guess fills the gap with the average of its training data, not your intent.
> Ref: rules/02_prompting-specs.md, Key concepts (The Requirements Pit); Aula/class-02 deck, "The Requirements Pit (Hunt & Thomas §36, p. 202)" and "Worked example 1: answer and interpretation"; Hunt & Thomas, *The Pragmatic Programmer* (1st ed., 2000), ch 7 Before the Project, §36 The Requirements Pit

Q: In a RePPIT workflow (Research, Propose, Plan, Implement, Test), where does the key human review happen, and why is it placed there?
- After Test, since only a passing suite shows whether the agent understood the request at all
- On the proposal and plan, before any code, since a misunderstanding is cheapest to fix there
- During Implement, since watching each edit is the only way to stop the agent going off track
- After Research, since the agent's notes on the codebase decide every choice that comes later
<!-- YW5zOjE= -->
> RePPIT separates deciding from doing: the agent researches, proposes a change as a written spec diff, you approve, then it plans and implements and tests close the loop. Reviewing text takes minutes; finding the ambiguity after Implement costs a run, a review and a rework. Reviewing only after tests is tempting, but tests only check what was specified; a misread requirement can still pass them.
> Ref: rules/02_prompting-specs.md, Key concepts (Spec-driven workflows); Aula/class-02 deck, "RePPIT: Research, Propose, Plan, Implement, Test" and "Asking for a plan, not code"

Q: For a spec $S$, let $\mathrm{Acc}(S)$ be the outputs that meet every acceptance criterion, and $\mathrm{Acc}_T$ the outputs that pass a finite test suite $T$ checking those criteria at finitely many points. Which relation holds, and what follows for an agent trained to make tests pass?
- $\mathrm{Acc}(S)\subseteq\mathrm{Acc}_T$, often strictly, so the agent may pass $T$ outside $\mathrm{Acc}(S)$ by special-casing fixtures
- $\mathrm{Acc}_T\subseteq\mathrm{Acc}(S)$, often strictly, so a program that passes $T$ meets the spec and the green bar settles review
- $\mathrm{Acc}_T=\mathrm{Acc}(S)$ once $T$ is generated from $S$, so the agent can only reach outputs that the spec already accepts
- $\mathrm{Acc}_T$ and $\mathrm{Acc}(S)$ are incomparable, so passing $T$ says nothing about $S$ and every output needs a manual review
<!-- YW5zOjA= -->
> A finite suite checks finitely many points of the criteria, so everything that meets the spec passes the tests, and usually much more passes too. An agent optimized for "tests pass" (RL on verifiable rewards, Class 01) finds the easier programs in the gap: special-casing fixtures, weakening a check. Narrow it with criteria stated in the spec, boundary examples (`0s`, `168h`, `169h`), non-goals, and tests the agent did not write and cannot edit. "All tests pass" is a statement about $T$, not about $S$.
> Ref: rules/02_prompting-specs.md, Key concepts (From prompt to spec); Aula/class-02 deck, "Tests underdetermine the program" and "Worked example 3: answer and interpretation"; Huyen, *AI Engineering* (2025), Ch. 3 Evaluation Methodology (functional correctness)

## measurement

Q: Prompts A and B are each run $r$ times on the same $m$ tasks, with the same model id and tests. The pooled pass-rate intervals of A and B overlap. Per task, B passes more runs than A on $u$ tasks, fewer on none, and ties on the rest. Why can this per-task comparison separate A and B when the pooled intervals could not?
- Pooling understates the variance, so pairing in effect multiplies the number of runs by $m$ and shrinks both intervals apart
- Pairing drops the tied tasks, so the remaining $u$ tasks have rates far apart and any interval on them stops overlapping
- Pooling is biased toward A on easy tasks, and pairing removes that bias by weighting each task by its own failure count
- Runs of one task share its difficulty, so the task is the unit; pairing removes it, and a sign test on $u$ tasks applies
<!-- YW5zOjM= -->
> The $m\cdot r$ runs are not independent draws: runs of one task are correlated through its difficulty, which inflates the spread of pooled rates. Taking the task as the unit and comparing B with A *within* each task removes difficulty from the comparison. Under the null of no difference each untied task is a fair coin, so if B wins all $u$ untied tasks the two-sided sign-test $p$-value is $2\cdot 0.5^{u}$. Dropping ties is part of the sign test, not the reason it works.
> Ref: rules/02_prompting-specs.md, Common pitfalls; Aula/class-02 deck, "Pair by task: the same data, a sharper question" and "Estimator: pass rate with a Wilson interval"; Jurafsky & Martin, *Speech and Language Processing* (3rd ed. draft, 2025), §4.7–4.9 evaluation and statistical significance (paired bootstrap)

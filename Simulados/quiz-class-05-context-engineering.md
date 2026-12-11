---
quiz: "Class 05 — Context Engineering and Agent-Ready Repositories: concepts"
tags:
  context-budget: "Context as a budget and how long contexts fail"
  context-techniques: "Compaction, retrieval and subagents"
  memory-skills-hooks: "Memory files, skills and hooks"
---

## context-budget

Q: How does context engineering differ from prompt engineering for a long-running coding agent?
- It is the same practice under a new name, focused on writing one good instruction per task
- It curates every token in the window across turns, keeping the smallest high-signal set
- It is about filling the window as fully as possible, so the agent never lacks information
- It is about choosing the largest model available, so the window never needs to be managed
<!-- YW5zOjE= -->
> Prompt engineering writes one good instruction; context engineering decides, at every step, which tokens are in the window (system prompt, tools, memory files, retrieved files, tool outputs, history), aiming for the smallest set of high-signal tokens. Filling the window is the opposite: context is a finite attention budget with diminishing returns.
> Ref: rules/05_context-engineering.md, Key concepts (Context engineering); Anthropic, *Effective context engineering for AI agents*; Biswas & Talukdar (2025) ch 7 Effective Agentic System Design Techniques

Q: Why is a long memory file costly even in sessions where the agent never needs most of it?
- It is read only once at session start, so its cost falls as the session grows longer
- It is stored in the model's weights, so a long file slowly changes the model's behaviour
- It is compressed by prompt caching to almost nothing, so the only cost is the first read
- It sits in the prompt prefix, so its tokens are paid again on every turn of the session
<!-- YW5zOjM= -->
> A token in the prefix is paid on every turn: standing cost times turns. Prompt caching discounts a stable prefix but does not make it free, and it is a prefix match, so one changed byte early invalidates everything after it. A long file also competes for attention and tends to clash with itself.
> Ref: rules/05_context-engineering.md, Key concepts (Standing cost × turns) and Common pitfalls; Aula/class-05 deck, "Pitfalls"

Q: The memory file says the project uses pytest, an older message in the session says unittest, and the agent switches between the two. Which long-context failure is this?
- Clash, because parts of the context contradict each other
- Poisoning, because a hallucination was cited again later
- Distraction, because the history outweighs the training
- Confusion, because superfluous tools were used anyway
<!-- YW5zOjA= -->
> Clash is contradictory information from different parts of the context; the deck uses exactly this pytest/unittest case. Poisoning is a hallucination or error that enters the context and is re-cited; here both statements were written by people, and the problem is that they disagree.
> Ref: rules/05_context-engineering.md, Key concepts (How long contexts fail); Breunig, *How Long Contexts Fail*

## context-techniques

Q: An agent made a wrong assumption about an API several turns ago and keeps repeating it. What is usually the better recovery?
- Keep arguing in the same session, since each correction outweighs the earlier wrong turn
- Paste the whole library source, since more context always overrides a wrong assumption
- Rewind or clear, then restate the task with what you learned in a fresh, clean context
- Raise the effort setting, since deeper thinking lets the model ignore its own past turns
<!-- YW5zOjI= -->
> "Fix it in the same session" often fails because the bad turn is still in context and keeps being re-cited (poisoning). Reset rather than argue: rewind or clear, then restate the task. Pasting more context adds distraction rather than removing the poisoned turn.
> Ref: rules/05_context-engineering.md, Key concepts (How long contexts fail); Aula/class-05 deck, failure-modes table and pitfall

Q: When is the right moment to compact a coding session's context?
- In the middle of debugging, so the summary keeps the newest failing hypothesis
- Never by hand, since auto-compaction always picks the right details to preserve
- At every turn, so the context window stays almost empty for the whole session
- At a task boundary such as green tests, with a focus line saying what to keep
<!-- YW5zOjM= -->
> Compact intentionally, at phase boundaries, with a focus instruction. Compacting mid-debugging is a listed pitfall because the summary loses the hypothesis being tested, and letting auto-compaction decide what matters is another.
> Ref: rules/05_context-engineering.md, Key concepts (Techniques: compaction) and Common pitfalls; HumanLayer ACE-FCA

Q: An agent must read about 40 files to find where configuration is loaded. Why hand that search to a subagent, and what does it cost?
- The files load faster in a subagent, and the cost is that its answer can never be checked
- Its reading stays in its own window and only a short report returns; it uses more tokens
- The subagent shares the main window, so nothing is lost; the cost is a slower first reply
- A subagent needs no brief, since it inherits the parent's whole context; it costs nothing
<!-- YW5zOjE= -->
> A subagent does the noisy fan-out reading in a separate window and returns a short result, so the files never enter the main context. The cost is more total tokens, and a summary can drop the detail you needed. It does not inherit the parent's context: the brief is all it knows.
> Ref: rules/05_context-engineering.md, Key concepts (Techniques: subagents); Aula/class-05 deck, subagents frame

## memory-skills-hooks

Q: Before an Agent Skill is used in a session, what part of it is already in the agent's context?
- Only its name and description from the frontmatter, which act as the trigger
- Its full SKILL.md body, so the agent knows every step before deciding to use it
- Its scripts' source code, so the agent can check them before running anything
- Nothing at all, since a skill loads only when the user types its slash command
<!-- YW5zOjA= -->
> Progressive disclosure: `name` and `description` are always in context, `SKILL.md` loads when relevant, and scripts and references load (or run) on demand. That is why the description matters most: it is the trigger, written as "use when …".
> Ref: rules/05_context-engineering.md, Key concepts (Techniques: progressive disclosure); Anthropic, *Equipping agents for the real world with Agent Skills*

Q: A memory-file rule says "always run the tests before finishing," and the agent skips it when busy. What is the robust fix?
- Rewrite the rule in capitals at the top of the memory file so it cannot be overlooked
- Repeat the rule in every prompt you send, so it always sits near the end of the context
- Add a Stop hook that runs the tests and blocks the agent from finishing while they fail
- Move the rule into a skill, so its description reminds the agent at the end of each task
<!-- YW5zOjI= -->
> A rule is a suggestion the model can rationalize past; a hook is code the harness runs on an event. "Hooks for invariants, prompts for judgment": a Stop hook that exits 2 while tests fail enforces it every time. Repeating or shouting the rule keeps it probabilistic.
> Ref: rules/05_context-engineering.md, Key concepts (Hooks vs rules) and Common pitfalls; Aula/class-05 deck, hooks frame

Q: In Claude Code, what happens when a PreToolUse hook exits with code 2?
- The call runs anyway, and the hook's stdout is appended to the tool result
- The call is blocked, and the hook's stderr is shown to the model as feedback
- The session ends at once, and the hook's output is written to a crash report
- The call is retried twice, and only the final attempt's result is kept by it
<!-- YW5zOjE= -->
> Exit code 2 blocks: for PreToolUse it blocks the tool call, for Stop it blocks stopping, and stderr goes to the model so it can adjust. This repo's `.claude/hooks/guard_context.py` uses exactly this to block unscoped recursive searches.
> Ref: rules/05_context-engineering.md, Key concepts (Hooks vs rules; Live material); Aula/class-05 deck, hooks frame

Q: Which content gives a project's CLAUDE.md or AGENTS.md the most value per token?
- Generic advice such as "write clean, readable code" that applies to every project
- Style rules that the formatter already enforces, so the agent never breaks them
- The full architecture document pasted inline, so the agent never has to open it
- Build, test and lint commands, and conventions the code itself does not reveal
<!-- YW5zOjM= -->
> Good memory files are short and true: commands to build, test and lint; conventions the code does not show; where detail lives. Leave out formatter-enforced style, generic advice and long docs (import or link them instead): they are loaded every session and most of it is ignored.
> Ref: rules/05_context-engineering.md, Key concepts (Memory files); Aula/class-05 deck, CLAUDE.md frame; Hunt & Thomas, *The Pragmatic Programmer* ch 3 The Basic Tools (§14 The Power of Plain Text)

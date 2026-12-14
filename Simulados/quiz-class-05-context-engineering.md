---
quiz: "Class 05 — Context Engineering and Agent-Ready Repositories: concepts"
tags:
  foundations: "Foundations: cost model, packing and compaction stated formally"
  context-budget: "Standing cost, caching and progressive disclosure"
  context-techniques: "Compaction, recovery and subagents"
  memory-skills-hooks: "Memory files and hooks"
---

## foundations

Q: A $P$-token prefix is resent unchanged on each of $T$ calls, all within the cache lifetime. Write the cache-write and cache-read prices as multiples of the input price, $w=p_{\text{cw}}/p_{\text{in}}$ and $\rho=p_{\text{cr}}/p_{\text{in}}$, with $\rho<1<w$. Which statement of when caching pays is correct?
- Caching is cheaper iff $T>(w-\rho)/(1-\rho)$, and the saving fraction rises toward $1-\rho$ as $T$ grows
- Caching is cheaper iff $T>w/\rho$, and the saving fraction rises toward $1$, so a long session costs nothing
- Caching is cheaper for every $T\ge1$, since a read costs $\rho<1$, and the saving is $1-\rho$ from call one
- Caching is cheaper iff $T>(1-\rho)/(w-\rho)$, and the saving fraction falls toward $\rho$ as $T$ grows
<!-- YW5zOjA= -->
> Proposition 2: with caching the prefix costs $P\,p_{\text{in}}(w+(T-1)\rho)$ against $TP\,p_{\text{in}}$ without, so caching wins iff $w+(T-1)\rho<T$, i.e. $T>T^\ast=(w-\rho)/(1-\rho)$. The saving $s(T)=1-\rho-(w-\rho)/T$ increases toward $1-\rho$: cheaper, never free. The first call is a write at $w>1$, so a single call costs more with caching. The result needs byte-identical prefixes, calls within the cache lifetime and a prefix above the minimum cacheable length.
> Ref: rules/05_context-engineering.md, Key concepts (Standing cost × turns); Aula/class-05 deck, "Proposition 2: break-even number of turns" and "Proposition 2 in numbers"; Huyen, *AI Engineering* (2025), Ch. 9 Inference Optimization (prompt caching)

Q: A session has $T$ calls; the context starts with $n_0$ standing tokens and grows by $\Delta$ tokens per call. You compact once after call $k<T$: one extra call reads the $n_0+k\Delta$ tokens and returns a $\sigma$-token summary, and calls $k+1,\dots,T$ start from $n_0+\sigma$. Which expression gives the input tokens saved, and what does it leave out?
- $(T-k)(k\Delta-\sigma)$; the summarizing call is free, so the count leaves out only the $\sigma$ output tokens
- $T(k\Delta-\sigma)-(n_0+k\Delta)$; every call saves, and the count leaves out the new prefix's cache write
- $(T-k)(k\Delta-\sigma)-(n_0+k\Delta)$; the count leaves out the quality loss of a lossy summary $\sigma$
- $(T-k)(\sigma-k\Delta)+(n_0+k\Delta)$; the count leaves out the quality loss of a lossy summary $\sigma$
<!-- YW5zOjI= -->
> Proposition 6: each of the $T-k$ later calls carries $\sigma$ instead of $k\Delta$ tokens of history, and the summarizing call re-reads the whole context once, so $\Sigma(k)=(T-k)(k\Delta-\sigma)-(n_0+k\Delta)$. It pays only if $\sigma<k\Delta$ and enough calls remain (compacting right before the end loses). Tokens are not the whole story: the summary is lossy, which is why the deck compacts at a task boundary and persists the live hypothesis first.
> Ref: rules/05_context-engineering.md, Key concepts (Techniques: compaction); Aula/class-05 deck, "Proposition 6: what one compaction saves" and "Proposition 6: proof and numbers"

Q: Retrieved chunks $d_i$ cost $c_i$ tokens and have estimated relevance $\hat r_i$; the budget is $B$ tokens. Assume relevance is additive, so packing maximizes $\sum_{i\in S}\hat r_i$ subject to $\sum_{i\in S}c_i\le B$. Let $G$ be greedy by $\hat r_i/c_i$, and $G^+$ the better of $G$ and the best single chunk that fits. Which statement is correct?
- $G$ is optimal, since taking chunks in ratio order is the exchange argument for the 0/1 problem
- $G$ can be arbitrarily far from the optimum, while $G^+$ always reaches at least half of it
- $G^+$ is optimal, since adding the best single chunk closes the gap greedy leaves in every case
- $G$ is within half of the optimum, while $G^+$ adds nothing, as one chunk never beats greedy
<!-- YW5zOjE= -->
> Proposition 5: under additive relevance packing is a 0/1 knapsack. Greedy can take a small high-ratio chunk and then fail to fit a large one (value 2 against $M$), so $G$ alone has no guarantee; the fractional relaxation gives $\mathrm{OPT}\le G+\text{best single}\le 2\,G^+$. $G^+$ is not optimal either (budget 7 with chunks $(5,10),(4,7),(3,5)$: $G^+=10$, optimum 12). Dropping additivity (duplicates, a function useless without its type) breaks the knapsack model itself.
> Ref: rules/05_context-engineering.md, Key concepts (Techniques: just-in-time retrieval); Aula/class-05 deck, "Proposition 5: packing is a 0/1 knapsack" and "Proposition 5: proof"; Huyen, *AI Engineering* (2025), Ch. 6 RAG and Agents (retrieval optimization)

## context-budget

Q: A $P$-token prefix is sent on each of $T$ calls within the cache lifetime. Prices are $p_{\text{in}}$ (input), $p_{\text{cw}}=w\,p_{\text{in}}$ (cache write) and $p_{\text{cr}}=\rho\,p_{\text{in}}$ (cache read), with $\rho<1<w$. A timestamp that changes on every call sits at token offset $j$ of the prefix. Which statement is correct?
- Each later call reads $P-j$ tokens and writes $j$; at $j=0$ the session costs $\rho\,TP\,p_{\text{in}}$, the cheapest layout
- Each later call reads all $P$ tokens, since the cache skips changed bytes; the timestamp costs only its own tokens
- Each later call writes all $P$ tokens whatever $j$ is; at $j=0$ the session costs $TP\,p_{\text{in}}$, as with no cache
- Each later call reads $j$ tokens and writes $P-j$; at $j=0$ the session costs $w\,TP\,p_{\text{in}}$, above no caching
<!-- YW5zOjM= -->
> Proposition 3: the cache matches a prefix byte for byte, so the match ends at the changed byte ($h_t=j$) and everything after it is written again ($c_t=P-j$). At $j=0$ every call is a full write, $K_0=TP\,p_{\text{cw}}=w\,K_{\text{none}}$, which is more than not caching at all. The fix is placement: put the volatile segment after the last breakpoint.
> Ref: rules/05_context-engineering.md, Common pitfalls (volatile content at the top); Aula/class-05 deck, "Proposition 3: one volatile byte early in the prefix" and "The cache prefix, drawn"; Huyen, *AI Engineering* (2025), Ch. 9 Inference Optimization (prompt caching)

Q: A session of $T$ calls has $k$ skills, each with a $d$-token description and a $b$-token body. Under progressive disclosure descriptions stand on every call, and the body of each used skill $u\in U$ stays loaded from its first use at call $t_u$. How many token-turns does disclosure cost?
- $T\,k\,d+\sum_{u\in U} b\,(T-t_u+1)$, against $T\,k\,b$ when every body is always loaded
- $T\,k\,(d+b)$, against $T\,k\,b$ when every body is always loaded, as used bodies stay on
- $k\,d+\sum_{u\in U} b\,t_u$, against $T\,k\,b$ when every body is always loaded at start
- $T\,k\,d+|U|\,b$, against $T\,k\,b$ when every body is always loaded, as a body is read once
<!-- YW5zOjA= -->
> Proposition 4: descriptions are standing segments ($kd$ tokens on each of $T$ calls); body $u$ is a segment from call $t_u$ to $T$, paid $b(T-t_u+1)$ times (Definition 2: a segment is paid once per call it stays in). A body is not "read once": once loaded it is resent on every later call. With $k=30$, $d=60$, $b=1{,}500$, $T=40$ and two bodies from call 21 the deck gets 132,000 against 1,800,000 token-turns.
> Ref: rules/05_context-engineering.md, Key concepts (Techniques: progressive disclosure); Aula/class-05 deck, "Proposition 4: progressive disclosure" and "Definition 2: segment lifetimes"

## context-techniques

Q: An agent made a wrong assumption about an API several turns ago and keeps repeating it. What is usually the better recovery?
- Keep arguing in the same session, since each correction outweighs the earlier wrong turn
- Paste the whole library source, since more context always overrides a wrong assumption
- Rewind or clear, then restate the task with what you learned in a fresh, clean context
- Raise the effort setting, since deeper thinking lets the model ignore its own past turns
<!-- YW5zOjI= -->
> "Fix it in the same session" often fails because the bad turn is still in context and keeps being re-cited (poisoning). Reset rather than argue: verify the fact, write the correction to a notes file, then rewind or clear and restate the task. Pasting more context adds distraction rather than removing the poisoned turn.
> Ref: rules/05_context-engineering.md, Key concepts (How long contexts fail); Aula/class-05 deck, "How long contexts fail (Breunig, 2025)" and "Worked example 2: answer and interpretation"

Q: When is the right moment to compact a coding session's context?
- In the middle of debugging, so the summary keeps the newest failing hypothesis
- Never by hand, since auto-compaction always picks the right details to preserve
- At every turn, so the context window stays almost empty for the whole session
- At a task boundary such as green tests, with a focus line saying what to keep
<!-- YW5zOjM= -->
> Compact intentionally, at phase boundaries, with a focus instruction, after writing what must survive to a file. Compacting mid-debugging is a listed pitfall because the summary loses the hypothesis being tested, and letting auto-compaction decide what matters is another. Compacting every turn pays the summarizing call over and over (Proposition 6's second term).
> Ref: rules/05_context-engineering.md, Key concepts (Techniques: compaction) and Common pitfalls; Aula/class-05 deck, "Pitfalls (1/2)" and "Worked example 4 (L05 Q11): when to compact --- steps"; HumanLayer ACE-FCA

Q: The parent agent's context of $n_p$ tokens is already cached. A sub-task takes $m$ calls; done inline its results add $R$ tokens to the parent, while a subagent starts cold on $n_c<n_p$ tokens and returns an $r$-token report; $T'$ parent calls follow. For which sub-task can delegation save tokens yet cost more money?
- A wide search (large $m$ and $R$, small $r$), as the child's one cold write outweighs every read it saves
- A two-line lookup ($m=1$, $R$ close to $r$), as the parent's tokens were cheap reads and the child writes cold
- Any sub-task with $n_c<n_p$, as a smaller child context always costs less money per call than the parent
- No sub-task at all, since saving input tokens always saves money once every token price is fixed and positive
<!-- YW5zOjE= -->
> Proposition 7: delegation saves $m(n_p-n_c)+(R-r)T'$ tokens, but money compares $m\,n_p\,p_{\text{cr}}+(R-r)T'p_{\text{cr}}$ (inline reads) against $n_c\,p_{\text{cw}}+(m-1)n_c\,p_{\text{cr}}$ (the child's cold write, then reads). For a one-call lookup with $R\approx r$ the child's write at $p_{\text{cw}}$ exceeds the parent's cheap read, so it saves tokens and loses money; the 40-file scout is the good case. Token savings and money savings differ because tokens are priced differently.
> Ref: rules/05_context-engineering.md, Key concepts (Techniques: subagents); Aula/class-05 deck, "Proposition 7: the cost of isolation" and "Proposition 7 in numbers: when a subagent does not pay"; Huyen, *AI Engineering* (2025), Ch. 6 RAG and Agents (agents)

## memory-skills-hooks

Q: In Claude Code, what happens when a PreToolUse hook exits with code 2?
- The call runs anyway, and the hook's stdout is appended to the tool result
- The call is blocked, and the hook's stderr is shown to the model as feedback
- The session ends at once, and the hook's output is written to a crash report
- The call is retried twice, and only the final attempt's result is kept by it
<!-- YW5zOjE= -->
> Hooks get the event as JSON on stdin. Exit code 2 blocks: for PreToolUse it blocks the tool call, for Stop it blocks stopping, and stderr goes to the model so it can adjust. The deck's `guard_secrets.py` uses exactly this to block reads of `.env` and key files, and this repo's `.claude/hooks/guard_context.py` blocks unscoped recursive searches.
> Ref: rules/05_context-engineering.md, Key concepts (Hooks vs rules; Live material); Aula/class-05 deck, "Hooks: deterministic guardrails" and "Two hook scripts: a memory file asks, a hook enforces"

Q: A 4,000-token CLAUDE.md for a C# web API holds: three paragraphs explaining REST; "IMPORTANT!!! Always write clean code"; a test command the solution no longer uses; "Never edit files under src/Generated/, they come from a generator"; a dated change log. Which triage follows the course's rules?
- Keep the REST text and the change log as useful context; delete the generated-files line, since a hook will cover it
- Keep every line but move them to the top of the file; rewrite the clean-code line in capitals so it cannot be skipped
- Delete the generated-files line and the test command; keep the clean-code line and the change log, as both are short
- Delete the REST text, the clean-code line and the log; fix the test command; keep the generated-files line, add a hook
<!-- YW5zOjM= -->
> A memory file is a standing segment, so each line must be true, checkable and not inferable from the code. The model knows REST; "clean code" is uncheckable pressure language; git holds the change log; the stale test command is a built-in clash and must be fixed. The generated-files rule is an invariant: a PreToolUse hook enforces it, and the line stays so the agent knows why and what to do instead. The rewrite is about 300 tokens, saving $3{,}700\times T$ token-turns per session.
> Ref: rules/05_context-engineering.md, Key concepts (Memory files; Hooks vs rules); Aula/class-05 deck, "Worked example 3: (a) classification and (c) the hook" and "A CLAUDE.md that earns its tokens"

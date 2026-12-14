---
quiz: "Class 12 — Building LLM-Powered Applications: concepts"
tags:
  foundations: "Foundations: retrieval metric, accuracy bound, caching break-even"
  app-shape: "Budgets, output contracts and elasticity"
  rag: "Retrieval-augmented generation"
  evaluation: "Measuring a RAG feature"
---

## foundations

Q: A retriever returns a ranking $r_q$ for each query $q$ in an eval set $Q$; each query has one gold chunk $g_q$, and $\mathrm{rank}_{r_q}(g_q)$ is its position, 1 being best and undefined if absent. Which definition of recall@$k$ does the course use, and what kind of metric is it?
- $\frac{1}{|Q|}\sum_{q}\mathbf 1[\mathrm{rank}_{r_q}(g_q)\le k]$: an end-to-end metric, the share of queries answered correctly from the top $k$ chunks
- $\frac{1}{|Q|}\sum_{q}\mathbf 1[\mathrm{rank}_{r_q}(g_q)\le k]$: a retrieval metric, whether the evidence was in the top $k$ shown to the model
- $\frac{1}{|Q|}\sum_{q}1/\mathrm{rank}_{r_q}(g_q)$: a retrieval metric, how high on average the gold chunk sits in each query's ranking
- $\frac{1}{|Q|}\sum_{q}\mathbf 1[\mathrm{rank}_{r_q}(g_q)= k]$: a retrieval metric, the share of queries whose gold chunk lands at position $k$
<!-- YW5zOjE= -->
> Recall@$k$ averages the indicator that the gold chunk was ranked within the first $k$. It is a retrieval metric and needs no model call; answer correctness, faithfulness and citation validity are generation metrics, so calling recall@$k$ end-to-end confuses the two stages. The reciprocal-rank average is a different metric (mean reciprocal rank), and the indicator of rank exactly $k$ ignores hits above $k$. With several gold chunks per query you must say whether you count the share found or "all found".
> Ref: rules/12_llm-apps.md, Key concepts (RAG, evaluate in two stages); Aula/class-12 deck, "Object 6: rankings and recall@$k$"; Jurafsky & Martin, *Speech and Language Processing* (3rd ed. draft, 12 Jan 2025), Ch. 14 Question Answering, Information Retrieval, and RAG (§14.1.4 Evaluation of Information-Retrieval Systems)

Q: In a RAG eval, let $R$ be the event that the gold chunk is in the retrieved top $k$ and $A$ the event that the answer is correct, so $P(A)=P(R)\,P(A\mid R)+(1-P(R))\,P(A\mid\bar R)$. Which statement of the course's bound, with the hypothesis it needs, is correct?
- If $P(A\mid R)\approx 1$, then $P(A)=P(R)$ exactly, so answer accuracy equals recall@$k$ whatever the generator does
- If $R$ and $A$ are independent, then $P(A)\le P(R)$, so retrieval recall caps accuracy whatever the corpus holds
- With no further hypothesis, $P(A)\le P(A\mid R)$, so the generator's accuracy on retrieved gold caps the whole system
- If $P(A\mid\bar R)\approx 0$, then $P(A)\le P(R)=$ recall@$k$, so no prompt change can lift accuracy above recall
<!-- YW5zOjM= -->
> The bound needs answers to require the gold chunk, $P(A\mid\bar R)\approx 0$; then $P(A)=P(R)P(A\mid R)\le P(R)$ because $P(A\mid R)\le 1$. Without it, $P(A)$ is a weighted average of $P(A\mid R)$ and $P(A\mid\bar R)$ and can exceed either bound when the model answers from memory or another chunk holds the answer. $P(A\mid R)\approx 1$ still leaves the term $(1-P(R))P(A\mid\bar R)$, and independence makes $P(A\mid R)=P(A)$, which gives no cap. Hence the rule: log "gold retrieved?" and "answer correct?" per question and fix retrieval first.
> Ref: rules/12_llm-apps.md, Key concepts (RAG, evaluate in two stages); Aula/class-12 deck, "Proposition 5: answer accuracy decomposes into retrieval and generation", "Diagnosing a wrong answer: retrieval or generation?"; Huyen, *AI Engineering* (2025), Ch. 6 RAG and Agents

Q: A request has a stable prefix of $P$ tokens and a variable part of $V$ tokens; the base input price is $p$ per token, a cache write costs $w\,p$ and a cache read $r\,p$ per prefix token, with $w>1>r$. A share $h$ of requests read the cache and the rest write it. Caching costs no more than no caching if and only if $h\ge h^*$. Which $h^*$ is correct, and what does it depend on?
- $h^*=\frac{1-r}{w-r}$, which depends only on the two multipliers $w$ and $r$, not on $P$, $V$ or $p$
- $h^*=\frac{w-1}{w-r}\cdot\frac{P}{P+V}$, which falls as the variable part $V$ grows relative to the prefix
- $h^*=\frac{w-1}{w-r}$, which depends only on the two multipliers $w$ and $r$, not on $P$, $V$ or $p$
- $h^*=\frac{w-1}{1-r}$, which depends only on the two multipliers $w$ and $r$, not on $P$, $V$ or $p$
<!-- YW5zOjI= -->
> Expected cost with caching is $p[h(rP+V)+(1-h)(wP+V)]$ against $p(P+V)$ without. The $V$ terms cancel; dividing by $pP$ gives $hr+(1-h)w\le 1$, i.e. $w-1\le h(w-r)$, so $h\ge (w-1)/(w-r)$. $(1-r)/(w-r)$ is the complement $1-h^*$, $(w-1)/(1-r)$ comes from dividing by the wrong gap, and $V$ cannot appear because it is paid identically in both regimes. The break-even is assumed, not proved, if a user-specific field sits before the breakpoint: then every request writes and $h=0$.
> Ref: rules/12_llm-apps.md, Key concepts (Caching, streaming, batching); Aula/class-12 deck, "Proposition 6: when caching pays", "Worked example 5: steps"; Huyen, *AI Engineering* (2025), Ch. 9 Inference Optimization (prompt caching)

## app-shape

Q: A tool-calling loop makes at most $S$ model calls; each call has a cap of $M$ output tokens, tool results are truncated to at most $T$ tokens, the initial prompt has $I_0$ tokens, and every call resends the whole history. Which bounds on one request hold?
- Total output at most $S\,M$; the input to call $s$ is at most $I_0+(s-1)(M+T)$, so the summed input is quadratic in $S$
- Total output at most $M$, since only the last call answers; the input to call $s$ is at most $I_0+(s-1)\,T$ tokens
- Total output at most $S\,M$; the input to call $s$ is at most $I_0+(s-1)\,M$, since tool results are not resent
- Total output at most $S\,M$; the input to call $s$ is at most $I_0$ tokens, since the cached prefix is never counted again
<!-- YW5zOjA= -->
> Each of at most $S$ calls emits at most $M$ tokens. Call $s$ resends the initial prompt plus, for every earlier step, the model's output ($\le M$) and the tool result ($\le T$), so its input is bounded by $I_0+(s-1)(M+T)$, and the sum over the loop is quadratic in $S$. Every call produces tokens, tool results are part of the resent history, and caching changes the price of prefix tokens, not their count. Without $S$, $M$ and $T$ no bound exists: OWASP LLM10 Unbounded Consumption.
> Ref: rules/12_llm-apps.md, Key concepts (Reliability, scalability, maintainability); Aula/class-12 deck, "Proposition 1: a step budget bounds the cost of one request", "Code 2 (Python): the tool-calling loop, with a budget"; Huyen, *AI Engineering* (2025), Ch. 6 RAG and Agents (agents, tools)

Q: An endpoint expects JSON with `answer` (non-empty string), `citations` (non-empty list of retrieved chunk ids) and `confidence` (a number in $[0,1]$). A Python validator checks `isinstance(conf, (int, float)) and 0 <= conf <= 1`, and the model returns `"confidence": true`. What happens, and what does the course prescribe?
- It is accepted as confidence 1.0, since `bool` is a subclass of `int`; reject booleans explicitly and port the test table too
- It is rejected by `json.loads`, since `true` is not a valid JSON value for a numeric field; the validator needs no change at all
- It is accepted as confidence 1.0, which is harmless since `true` and 1 both mean full confidence; the validator needs no change
- It is rejected by the range check, since `True` compares as neither above 0 nor below 1; the validator needs no change at all
<!-- YW5zOjA= -->
> `json.loads` turns `true` into Python `True`, and `True` is an `int` equal to 1, so a naive type check passes it as confidence 1.0 (output R4 in the worked example). A boolean is not a confidence: the validator must reject `bool` before the numeric check. The deck lists this as a language trap in validators and asks you to port the test table along with the code (the C# version with System.Text.Json behaves differently). The range comparison of `True` succeeds, which is exactly why it slips through.
> Ref: rules/12_llm-apps.md, Key concepts (Structured outputs); Aula/class-12 deck, "Worked example 4: the validator (a)", "Worked example 4: observed outcomes (b) and what to do (c)", "Pitfalls 1: output handling"

Q: An "ask the docs" endpoint runs as a stateless serving function behind a load balancer. During bursts of traffic the LLM provider returns HTTP 429. Using the distinction in *Fundamentals of Software Architecture* between scalability and elasticity, which characteristic is threatened, and what does the course add?
- Scalability, the ability to serve many concurrent users; add instances behind the load balancer until the 429 responses stop
- Elasticity, the ability to absorb bursts; add more instances, since a stateless function scales out horizontally to absorb any burst
- Scalability, the ability to serve many concurrent users; pin each user to one instance with the session kept in memory
- Elasticity, the ability to absorb bursts; add a queue, jittered backoff and a fallback, since instances cannot lift the limit
<!-- YW5zOjM= -->
> Scalability is handling a large number of concurrent users without serious degradation; elasticity is handling bursts of requests. A 429 during a burst is an elasticity problem, and it comes from the provider's rate limit, which caps you no matter how many instances you run, so horizontal scaling alone does not help. The fix is a queue, exponential backoff with jitter under a deadline, and an honest degraded fallback. Pinning sessions to instance memory breaks the stateless serving pattern.
> Ref: rules/12_llm-apps.md, Key concepts (Stateless serving); Aula/class-12 deck, "Exercise 2: scalability or elasticity? (FSA; Lista L12, Q5)", "Stateless serving function (ML Design Patterns, ch 5, DP 16)"; Huyen, *AI Engineering* (2025), Ch. 10 AI Engineering Architecture and User Feedback

## rag

Q: A lexical ranker and a dense ranker each return a top-$L$ list, and the lists are fused by $\mathrm{RRF}(d)=\sum_r 1/(k+\mathrm{rank}_r(d))$ with constant $k>0$; a document absent from a list gets nothing from it. Compare a document found by only one ranker with one found by both. Which statement is correct?
- The single find scores at most $\frac{1}{k+1}$ and the double find at least $\frac{2}{k+L}$, so if $L>k+2$ every single find ranks below; pass only the fused top 3 to the model
- The single find scores at most $\frac{1}{k+1}$ and the double find at least $\frac{2}{k+L}$, so if $L<k+2$ every single find ranks below; pass a generous fused list to a reranker
- The single find scores at most $\frac{1}{k+L}$ and the double find at least $\frac{2}{k+1}$, so for every $L$ the single find ranks below; RRF then makes a reranker unnecessary
- The single find scores at most $\frac{1}{k}$ and the double find at least $\frac{1}{k+L}$, so a top single find can beat agreement; raise $k$ to favour such single finds
<!-- YW5zOjE= -->
> A single find gets one term, largest at rank 1: $1/(k+1)$. A double find at ranks $\le L$ gets two terms, each at least $1/(k+L)$. $2/(k+L)>1/(k+1)$ iff $L<k+2$, so with top-50 lists and $k=60$ RRF rewards agreement and every single find falls below. That is why the gold chunk found only by BM25 in the worked example lands fourth, and why the fused candidate list handed to a reranker must be generous: fusion builds recall, the reranker supplies precision. Raising $k$ flattens rank weights further, it does not favour single finds.
> Ref: rules/12_llm-apps.md, Key concepts (RAG, hybrid search; reranking); Aula/class-12 deck, "Proposition 4: RRF needs no score normalisation", "Worked example 2: answer and interpretation"; Huyen, *AI Engineering* (2025), Ch. 6 RAG and Agents (retrieval algorithms: reciprocal rank fusion)

Q: Why does the course recommend combining BM25 keyword search with dense vector retrieval in a RAG pipeline?
- Dense retrieval cannot handle long documents, so BM25 takes over whenever a chunk exceeds the size limit
- BM25 produces embeddings that are cheaper to store, so mixing both cuts the size of the vector index
- Dense vectors miss exact identifiers such as error codes, while keyword search misses paraphrases
- BM25 scores are calibrated probabilities, so they correct the cosine scores before the two are summed
<!-- YW5zOjI= -->
> Identifiers, error codes and API names are lexical problems that an inverted index handles well and embeddings blur; paraphrases are semantic problems that dense vectors handle and BM25 misses. Hybrid search runs both and fuses the rankings. BM25 builds an inverted index, not embeddings, and its unbounded scores cannot be added to cosines, which is why fusion works on ranks.
> Ref: rules/12_llm-apps.md, Key concepts (RAG); Aula/class-12 deck, "Lexical retrieval: an inverted index and BM25", "Hybrid search: fuse lexical and dense rankings"; Kleppmann, Designing Data-Intensive Applications, ch 3 (Storage and Retrieval: indexes); Jurafsky & Martin, *Speech and Language Processing* (3rd ed. draft, 12 Jan 2025), Ch. 14 Question Answering, Information Retrieval, and RAG (§14.1 Information Retrieval, §14.2 Information Retrieval with Dense Vectors)
> Similar: rules/12_llm-apps.md, Self-check question 3

Q: An "ask the docs" assistant keeps citing an internal policy that was deleted from the wiki a month ago. Its index is updated each night from an export of the pages created or edited that day. Which diagnosis and fix does the course point to?
- The embedding model has drifted; re-embed the corpus with the newest model so the deleted policy stops matching queries
- The prompt cache still holds the old policy; put a timestamp in the system prompt so every request writes a fresh entry
- The reranker favours older chunks; lower the RRF constant so that recently added chunks outrank the older ones
- The ingest never propagates deletions; feed the index from an ordered change log that applies deletes as well as inserts
<!-- YW5zOjM= -->
> An index is derived data, kept consistent with its source by applying the source's changes in order (change data capture, DDIA ch 11). An export of created and edited pages carries no deletions, so the deleted policy stays in the index and keeps being cited: the stale-index pitfall. Re-embedding does not remove a chunk that ingestion never deletes, a timestamp in the system prompt only destroys cache hits, and the RRF constant reorders candidates without removing any.
> Ref: rules/12_llm-apps.md, Key concepts (Streams); Aula/class-12 deck, "Keeping the index fresh: streams and change data capture", "Pitfalls 4: security and operations"

## evaluation

Q: A dense-only and a hybrid configuration are run on the same 30 eval questions. Hybrid is right where dense is wrong on $b=6$ questions, the reverse holds on $c=1$, and the two agree on the rest. What does the course conclude?
- Compare paired outcomes with an exact sign test on the discordant questions only; 6 to 1 is not significant at 5%, so it is a lead
- Compare the two accuracies as independent samples; their Wilson intervals do not overlap, so hybrid is better on this corpus at the 5% level
- Run a sign test over all 30 questions, scoring each tie as half a win for each side; the many ties make the gain significant at 5%
- Skip the test, since 6 wins against 1 is a sixfold improvement; an effect this large is decisive on its own without uncertainty
<!-- YW5zOjA= -->
> The questions are shared, so outcomes are paired and only discordant pairs carry information. Under no difference each is a fair coin; with $b=6$, $c=1$ the two-sided exact sign test (McNemar's exact form) gives $p=0.125$, and even 6 to 0 is the minimum for $p<0.05$. Treating the configurations as independent samples throws away the pairing, and on 30 questions the two accuracy intervals overlap widely. Ties carry no information about direction. Report the counts and the test and treat a small win as a direction to investigate.
> Ref: rules/12_llm-apps.md, Learning goals; Aula/class-12 deck, "Comparing dense and hybrid on the same questions", "How uncertain is a score on 30 questions?"; Jurafsky & Martin, *Speech and Language Processing* (3rd ed. draft, 12 Jan 2025), §4.9 statistical significance testing; Huyen, *AI Engineering* (2025), Ch. 4 Evaluate AI Systems

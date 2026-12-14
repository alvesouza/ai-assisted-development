---
quiz: "Class 12 — Building LLM-Powered Applications: foundations"
tags:
  foundations: "Foundations: the problem, what solved means, and how we know"
  formal-setup: "Formal definition of the problem"
  conditions: "Correctness and acceptance conditions"
  assumptions: "Working assumptions and what each one buys"
  formal-results: "How results are stated formally"
  empirics: "How results are measured and tested"
---

## foundations

Q: The course models an LLM call inside an application as a particular kind of dependency. Which model, and which design obligation follows from it?
- A slow, costly, non-deterministic remote call that can fail, so it needs timeouts, retries, validation and budgets
- A deterministic pure function, so its outputs can be cached forever and need no validation once the prompt is fixed
- A trusted internal library, so its output can be passed straight to SQL, shell or HTML without any extra handling
- A stateful session server, so each user must be pinned to one instance that keeps the whole conversation in memory
<!-- YW5zOjA= -->
> DDIA's reliability, scalability and maintainability apply unchanged: the call can fail, time out or return malformed output. Hence timeouts, retries with backoff for idempotent calls, fallbacks, validation of output as untrusted input, and budgets against unbounded consumption.
> Ref: rules/12_llm-apps.md, Key concepts (Reliability, scalability, maintainability); Aula/class-12 deck, "An LLM call is a remote dependency with four bad habits", "Object 9: faults and failures (DDIA ch 1)"

Q: The course orders three shapes for a feature: a single call, a fixed workflow, and an agent. What is the criterion for moving to a more autonomous shape?
- Move right whenever the model supports tool use, since agents are the more capable shape for every application
- Move right only when an eval shows the simpler shape fails, since each step buys flexibility with cost and latency
- Move right when the prompt grows long, since a workflow or an agent can split a long prompt into several calls
- Move right when latency must fall, since agents run steps in parallel and so return faster than one single call
<!-- YW5zOjE= -->
> In workflows code decides the steps; in agents the model does. Each step right buys flexibility with latency, cost and a larger eval surface, so the rule is the simplest shape that passes your evals. An agent where a two-step workflow would do is a listed pitfall.
> Ref: rules/12_llm-apps.md, Learning goals; Aula/class-12 deck, "Object 2: three application shapes", "Layer 1: choose the shape --- call, workflow or agent", "Worked example 1: answer and interpretation"; Huyen, *AI Engineering* (2025), Ch. 6 RAG and Agents (agents)

## formal-setup

Q: In the course's tool-calling loop inside an app, which division of responsibility between model and code is correct?
- The model executes the tool and applies the authorization rules written in the system prompt, and code logs it
- The model proposes a name and JSON arguments; your code runs it under your own authorization and returns a result
- The model's provider executes the tool on its servers, and your code only reads the final answer from the response
- Your code decides every call in advance, and the model only formats the results of the calls into the final answer
<!-- YW5zOjE= -->
> The model proposes a call; your code runs it with your own authorization and returns a tool_result, marking errors with is_error so the model can recover, under a step budget. Authorization lives in code, never in the prompt. The last option describes a workflow, not tool calling.
> Ref: rules/12_llm-apps.md, Key concepts (Tool calling in apps); Aula/class-12 deck, "Layer 4: tool calling inside a product", "Code 2 (Python): the tool-calling loop, with a budget"; Huyen, *AI Engineering* (2025), Ch. 6 RAG and Agents (tools)

Q: With rankers r each giving document d a rank, reciprocal rank fusion scores $\text{RRF}(d)=\sum_r 1/(k+\text{rank}_r(d))$. Why does it need no score normalization?
- Because $k$ rescales each ranker's raw scores to the unit interval, so scores from BM25 and cosine become comparable
- Because it averages raw scores and divides by $k$, which cancels any difference in scale between the two rankers
- Because it uses only ranks, not raw scores, so BM25 and cosine scores on different scales never enter the formula
- Because it keeps only documents ranked first by every ranker, so no score from either ranker is ever compared
<!-- YW5zOjI= -->
> RRF sums $1/(k+\text{rank})$ over rankers; only positions matter, so BM25 scores and cosine similarities, which live on different scales, are never compared. The constant $k$, often 60, damps the advantage of top ranks; it does not rescale scores.
> Ref: rules/12_llm-apps.md, Key concepts (RAG, hybrid search); Aula/class-12 deck, "Hybrid search: fuse lexical and dense rankings", "Proposition 4: RRF needs no score normalisation"; Huyen, *AI Engineering* (2025), Ch. 6 RAG and Agents (retrieval algorithms: reciprocal rank fusion)

## conditions

Q: A forced tool call already shapes the model's answer to a JSON schema. What acceptance condition does the course still impose before using the output?
- None, since a forced tool call guarantees the output matches the schema exactly, so validation would be redundant
- Ask the model to confirm that its own JSON is valid, and re-run the request whenever it answers that it is not
- Parse it with a regular expression for each field, since free-text parsing tolerates small deviations better
- Validate it in code on receipt: its shape against the schema and its meaning, such as citations among retrieved ids
<!-- YW5zOjM= -->
> The output contract is a pair: a schema for the shape and a validator that also checks meaning in the request's context. Constrained decoding guarantees shape at best, never meaning: a fabricated or injected citation is schema-valid, and only the check that every citation was retrieved for this request catches it. Output is untrusted input (OWASP LLM05), validated at the boundary; on failure retry once with the error, then fail closed. Asking the model to vouch for itself and regex parsing of free text are listed pitfalls.
> Ref: rules/12_llm-apps.md, Key concepts (Structured outputs) and Common pitfalls; Aula/class-12 deck, "Object 3: the output contract", "Layer 3: structured output --- constrain, then validate"; Huyen, *AI Engineering* (2025), Ch. 2 Understanding Foundation Models (structured outputs)

Q: Answers from a RAG assistant are often wrong. Under the course's two-stage definition of correctness, what is checked first?
- Faithfulness of the answer to the retrieved text, since a faithful answer is correct by definition in RAG
- The prompt wording, since most wrong answers come from instructions the model does not follow in generation
- The model size, since a larger model will answer correctly from whatever chunks are placed in its context
- Retrieval recall@k of the gold chunk, since a model cannot answer from a passage that was never retrieved
<!-- YW5zOjM= -->
> RAG is evaluated in two stages: retrieval (recall@k of the gold passage) and generation (faithfulness, correctness, citation validity). Most quality problems are retrieval problems; evaluating only final answers makes a retrieval miss look like a model failure, and tuning prompts then fixes nothing.
> Ref: rules/12_llm-apps.md, Key concepts (RAG, evaluate in two stages); Aula/class-12 deck, "Layer 5: retrieval-augmented generation (Lewis et al., 2020)", "Diagnosing a wrong answer: retrieval or generation?"; Jurafsky & Martin, *Speech and Language Processing* (3rd ed. draft, 12 Jan 2025), Ch. 14 Question Answering, Information Retrieval, and RAG; Huyen, *AI Engineering* (2025), Ch. 6 RAG and Agents

## assumptions

Q: Dense retrieval scores relevance by cosine similarity of embeddings. Which assumption does that rest on, and what breaks if the embedding model changes?
- That vectors of any two embedding models share one space, so a new model only needs to embed new documents
- That cosine is scale-free, so a new model changes nothing as long as all of the vectors keep the same length
- That query and documents are embedded by the same model; a new model means re-embedding the whole corpus
- That chunks are fixed-size, so a new model requires re-chunking the corpus but keeps all of the old vectors
<!-- YW5zOjI= -->
> Cosine similarity compares vectors only within one embedding space. Vectors from different models are not comparable, so switching models means a new index version, built side by side and switched atomically. Mixing models in one index is a listed pitfall.
> Ref: rules/12_llm-apps.md, Key concepts (RAG, embeddings) and Common pitfalls; Aula/class-12 deck, "Object 5: embeddings and cosine similarity", "Proposition 3: why mixing embedding models breaks retrieval"; Jurafsky & Martin, *Speech and Language Processing* (3rd ed. draft, 12 Jan 2025), Ch. 6 Vector Semantics and Embeddings (§6.4 Cosine for measuring similarity)

Q: Prompt caching assumes a particular layout of the request. Which layout, and what breaks a cache hit?
- Variable user input first and stable rules last, so the cache keys on the user and reuses the rules for each one
- A stable prefix of tools, rules and documents first, then the variable part; any prefix change breaks it
- Any order, since the cache hashes the set of blocks and ignores their position, so only new content breaks it
- A random order per request, since shuffling prevents stale cache entries; only the model id change breaks it
<!-- YW5zOjE= -->
> The cache matches on an identical prefix. Putting user-specific data in the cached prefix, or reordering it, loses hits. Streaming improves time-to-first-token but not cost; batch APIs trade latency for cost on offline jobs.
> Ref: rules/12_llm-apps.md, Key concepts (Caching, streaming, batching) and Common pitfalls; Aula/class-12 deck, "Object 7: prompt prefix and cache", "Layer 6: prompt caching --- what goes in the prefix"; Huyen, *AI Engineering* (2025), Ch. 9 Inference Optimization (prompt caching)

## formal-results

Q: DDIA ch 4 treats output schemas as data formats read and written by different versions. Which statement of the compatibility rule is correct?
- Rename fields freely, since every reader is redeployed with the writer and versions never coexist in production
- Remove unused fields at once, since forward compatibility only requires that new readers accept new writers
- Repurpose old fields for new meanings, since that keeps the schema small and readers need not change their code
- Add only optional fields, never repurpose an old field, and version schemas so old and new readers both still work
<!-- YW5zOjM= -->
> Prompts, schemas and stored embeddings have readers and writers in different versions, so backward and forward compatibility both matter. The rule is to add optional fields, never repurpose one, version explicitly, and log the versions with every response.
> Ref: rules/12_llm-apps.md, Key concepts (Encoding and evolution); Aula/class-12 deck, "Object 8: versions and compatibility (DDIA ch 4)", "Layer 8: evolution --- schemas, prompts and indexes change"; Kleppmann, Designing Data-Intensive Applications, ch 4 (Encoding and Evolution)

Q: Which statement of when to retry a failed LLM call is correct and complete?
- Retry every failure at once and without limit, since providers fail transiently and an answer always arrives later
- Retry only when the output fails validation, since timeouts and rate limits mean the request can never succeed
- Retry with exponential backoff and jitter, only for idempotent calls, then fall back or degrade honestly
- Never retry, since a non-deterministic model would produce a different answer and so break reproducibility
<!-- YW5zOjI= -->
> Retries are safe only for idempotent requests, and backoff with jitter avoids hammering a provider returning 429s. When retries are exhausted, fall back to a smaller model or a cannot-answer-now response; if retrieval finds nothing, say so rather than let the model improvise. The SDKs already retry some errors themselves, so do not stack a second loop without counting, and do not trust $p^n$ arithmetic for $n$ attempts: outages and 429 bursts are correlated.
> Ref: rules/12_llm-apps.md, Key concepts (Reliability, scalability, maintainability); Aula/class-12 deck, "Layer 7: reliability --- timeouts, retries, fallbacks", "Pitfalls 3: cost and latency"

## empirics

Q: Anthropic reports that contextual embeddings plus contextual BM25 plus reranking cut top-20 retrieval failures by 67% on its test sets. How does the course say to use that number?
- As a hypothesis to test on your own eval set, comparing configurations with confidence intervals
- As a guarantee for any corpus, since the reduction was measured on several test sets and so it generalizes
- As a reason to skip retrieval evals, since the published reduction already shows the method's retrieval quality
- As evidence that reranking alone explains the gain, since the other two changes showed no effect on retrieval
<!-- YW5zOjA= -->
> The published table is a result on Anthropic's test sets, not on your corpus. The course treats it as a hypothesis and asks you to rerun the comparison on your own eval set with confidence intervals, measuring retrieval recall separately from answer quality.
> Ref: rules/12_llm-apps.md, Key concepts (RAG); Aula/class-12 deck, "What the numbers say elsewhere: contextual retrieval", "Threats to validity"; Huyen, *AI Engineering* (2025), Ch. 6 RAG and Agents (retrieval optimization)

Q: Which per-request log fields does the course require so that a past answer can be reproduced and evaluated?
- Prompt version, model id, index version, retrieved chunk ids, tokens, latency, cost and the validation result
- Only the final answer and a user rating, since those two fields are all an eval needs to score a past response
- The full prompt with all personal data, since redacting it makes the answer impossible to reproduce later
- Only latency and error codes, since correctness is measured offline and so needs nothing from production logs
<!-- YW5zOjA= -->
> Pinning and logging versions (MLDP ch 6) makes answers reproducible; chunk ids separate retrieval from generation failures; tokens, latency and cost track budgets. Failures feed the Class 11 eval set. Prompts with personal data follow data-protection rules: log identifiers, redact.
> Ref: rules/12_llm-apps.md, Key concepts (Observability and reproducibility); Aula/class-12 deck, "Layer 9: observability --- log what an eval needs", "Code 8 (Python): one log line per request"; Huyen, *AI Engineering* (2025), Ch. 10 AI Engineering Architecture and User Feedback (monitoring and observability)

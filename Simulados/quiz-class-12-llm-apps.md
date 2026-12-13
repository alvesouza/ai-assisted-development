---
quiz: "Class 12 — Building LLM-Powered Applications: concepts"
tags:
  app-shape: "Call, workflow or agent; structured output and tools"
  rag: "Retrieval-augmented generation"
  serving-ops: "Caching, evolution and observability"
---

## app-shape

Q: A feature extracts a fixed set of fields from each uploaded invoice in one step. Which shape does the course recommend?
- An agent, because extraction may need tools, and agents can decide for themselves which ones to call
- A single call with good context, since the task is predictable and simpler shapes are cheaper to test
- An orchestrator-workers workflow, since splitting the document among workers always improves accuracy
- An evaluator-optimizer loop, since repeated self-critique is the standard way to make extraction reliable
<!-- YW5zOjE= -->
> Use the simplest thing that works: classification, extraction and rewriting fit a single call. Each step toward workflows and agents buys flexibility at the price of latency, cost and a larger eval surface, so move right only when an eval shows you need to. Agents are for open-ended tasks whose path cannot be predicted.
> Ref: rules/12_llm-apps.md, Learning goals; deck class-12, "Call, workflow or agent?"
> Similar: rules/12_llm-apps.md, Self-check question 1

Q: Why should an application validate JSON that a forced tool call has already shaped to a schema?
- Because forced tool calls return plain text, so the JSON must be parsed out with a regular expression first
- Because validation makes the provider charge fewer output tokens for every call that passes the schema
- Because the schema is only a hint to the model, and the provider ignores it whenever the output is long
- Because model output is untrusted input, and code must catch shape violations, then retry or fail closed
<!-- YW5zOjM= -->
> Use structured output or a forced tool call, then validate on receipt anyway (Pydantic, System.Text.Json plus schema), treating model output as untrusted input (OWASP LLM05). On failure, retry once with the validation error in the prompt, then fail closed. Parsing free-form text with regexes is the pitfall structured output exists to avoid.
> Ref: rules/12_llm-apps.md, Key concepts (Structured outputs) and Common pitfalls
> Similar: rules/12_llm-apps.md, Self-check question 2

Q: In an LLM application that uses tool calling, where should the authorization rules for a tool call be enforced?
- In the application code that executes the call, since the model only proposes a name and arguments
- In the system prompt, which tells the model which users may trigger which tools and is read each turn
- In the tool description, which the model reads before choosing a tool and so respects automatically
- In the model's fine-tuning data, so that it learns never to propose calls the current user cannot make
<!-- YW5zOjA= -->
> The model proposes a call; your code executes it under your authorization rules and returns the result. Authorization lives in code, never in the prompt, because prompts and tool descriptions are text the model may not follow, and injected content can override them.
> Ref: rules/12_llm-apps.md, Key concepts (Tool calling in apps)

## rag

Q: Why does the course recommend combining BM25 keyword search with dense vector retrieval in a RAG pipeline?
- Dense retrieval cannot handle long documents, so BM25 takes over whenever a chunk exceeds the size limit
- BM25 produces embeddings that are cheaper to store, so mixing both cuts the size of the vector index
- Dense vectors miss exact identifiers such as error codes, while keyword search misses paraphrases
- BM25 scores are calibrated probabilities, so they correct the cosine scores before the two are summed
<!-- YW5zOjI= -->
> Identifiers, error codes and API names are lexical problems that an inverted index handles well and embeddings blur; paraphrases are semantic problems that dense vectors handle and BM25 misses. Hybrid search runs both and fuses the rankings. BM25 builds an inverted index, not embeddings.
> Ref: rules/12_llm-apps.md, Key concepts (RAG); Kleppmann, Designing Data-Intensive Applications, ch 3 (Storage and Retrieval: indexes); Jurafsky & Martin, *Speech and Language Processing* (3rd ed. draft, 2020), Ch. 23 §23.1 Information Retrieval (tf-idf and BM25)
> Similar: rules/12_llm-apps.md, Self-check question 3

Q: Why does reciprocal rank fusion not need the lexical and dense scores to be normalized before combining them?
- Because it averages the raw scores of both rankers, and the averaging step cancels their scale difference
- Because it uses only each document's rank in each list, so the scorers' incompatible scales never matter
- Because it keeps only documents that appear in both lists, so their scores are compared on a shared basis
- Because the constant k rescales every score into the zero-to-one range before the rankings are combined
<!-- YW5zOjE= -->
> RRF sums one over k plus the document's rank in each ranker's list. It never touches the raw BM25 or cosine scores, so their incompatible scales do not matter. The constant k only damps the weight of top ranks; it does not rescale scores, and documents found by only one ranker still receive a score.
> Ref: rules/12_llm-apps.md, Key concepts (RAG) and Code patterns; deck class-12, "Hybrid search and reciprocal rank fusion"

Q: A RAG assistant gives a wrong answer. How do you tell whether retrieval or generation failed?
- Increase the temperature and regenerate; if the answer then changes, the failure was in generation
- Tune the prompt until the answer is correct; whatever the prompt fixed shows which stage was at fault
- Swap in a larger generation model; if the answer is still wrong, the failure must lie in retrieval
- Check whether the gold passage was in the retrieved top k; if it was, judge faithfulness to that text
<!-- YW5zOjM= -->
> Evaluate in two stages: retrieval by recall@k of the gold passage, then generation by faithfulness, correctness and citation validity. Most RAG quality problems are retrieval problems, and tuning prompts when the right chunk was never retrieved is a named pitfall. Evaluating only final answers makes retrieval failures look like model failures.
> Ref: rules/12_llm-apps.md, Key concepts (RAG) and Common pitfalls; Berryman & Ziegler, *Prompt Engineering for LLMs* (2024), Ch. 5 Prompt Content ("Retrieval-Augmented Generation")
> Similar: rules/12_llm-apps.md, Self-check question 5

Q: A team switches its RAG system to a new embedding model. What must it do with the existing index?
- Re-embed the whole corpus into a new index version, since vectors from different models are not comparable
- Embed only new documents with the new model, since old vectors remain valid for cosine similarity search
- Embed queries with the new model and keep the old document vectors, since only the queries changed meaning
- Rescale the old vectors to unit length, since normalization makes vectors from any two models comparable
<!-- YW5zOjA= -->
> Query and documents must be embedded by the same model; vectors from different models live in different spaces, so mixing them in one index is a named pitfall. The new index is built side by side as a new version and switched atomically. Normalizing length does not align two different vector spaces.
> Ref: rules/12_llm-apps.md, Key concepts (RAG; Encoding and evolution) and Common pitfalls; Lakshmanan, Robinson & Munn, Machine Learning Design Patterns, ch 2 (Data Representation Design Patterns, incl. Design Pattern 2: Embeddings)
> Similar: rules/12_llm-apps.md, Self-check question 4

## serving-ops

Q: A team inserts each user's name and account details at the start of the system prompt, ahead of long reference documents, and prompt-cache hits drop sharply. Why?
- Prompt caching works only for responses, so any change to the system prompt is ignored by the cache
- User data is never cacheable under provider policy, so the whole request is excluded from caching
- The cache rewards a stable prefix, and a per-user part placed first changes the prefix on every request
- Long reference documents exceed the cache size limit, so adding user data pushed the prompt past it
<!-- YW5zOjI= -->
> Prompt caching rewards a stable prefix (system prompt, tool definitions, long documents) with the variable part last; any change in the prefix invalidates the cache. Putting user-specific data in the prefix, or reordering it, is a named pitfall. Prompt caching and response caching are different mechanisms.
> Ref: rules/12_llm-apps.md, Key concepts (Caching, streaming, batching) and Common pitfalls
> Similar: rules/12_llm-apps.md, Self-check question 6

Q: An LLM feature's JSON output schema is already parsed by existing clients. Following the encoding-and-evolution principles the course takes from Kleppmann, how should a new piece of information be added?
- Repurpose an old field that few clients read, so clients keep the same shape and need no code changes
- Add it as a new optional field and version the schema, keeping old and new readers compatible
- Replace the schema in place and redeploy all clients at once, so no two versions coexist in production
- Encode it inside an existing free-text field, so the schema stays frozen while the content evolves
<!-- YW5zOjE= -->
> Output schemas are data formats with readers and writers in different versions, so keep backward and forward compatibility: add optional fields, never repurpose a field, version prompts and schemas explicitly, and log the versions with each response. Repurposing a field silently breaks every reader that still trusts its old meaning.
> Ref: rules/12_llm-apps.md, Key concepts (Encoding and evolution); Kleppmann, Designing Data-Intensive Applications, ch 4 (Encoding and Evolution)
> Similar: rules/12_llm-apps.md, Self-check question 7

Q: What should an LLM feature log per request so that a bad answer from last week can be reproduced and debugged?
- Only the final output and a user rating, since storing anything more creates personal-data risk
- The full prompt text for every user, kept indefinitely, since raw prompts are all a debugger needs
- Aggregate latency and cost per day, since per-request detail is too noisy to be useful for debugging
- Prompt version, model id, retrieved chunk ids, tokens, latency, output and the validation result
<!-- YW5zOjM= -->
> Logging versions and retrieved chunk ids lets a past answer be reproduced with pinned versions, and failures can then be fed back into the eval set. Logging full prompts that contain personal data is a pitfall, so log identifiers and apply retention and redaction rules; aggregates alone cannot explain one bad answer.
> Ref: rules/12_llm-apps.md, Key concepts (Observability and reproducibility) and Common pitfalls; Lakshmanan, Robinson & Munn, Machine Learning Design Patterns, ch 6 (Reproducibility Design Patterns)
> Similar: rules/12_llm-apps.md, Self-check question 8

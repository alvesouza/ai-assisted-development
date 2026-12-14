# Unit 12 - Building LLM-powered applications

> **Class** - 12 (deck: Aula/class-12/class-12-llm-apps.pdf; lab: Labs/lab-12-llm-apps/)
> **Main book** - Kleppmann, *Designing Data-Intensive Applications*, ch 1 (Reliable, Scalable, and Maintainable Applications), ch 3 (Storage and Retrieval: indexes), ch 4 (Encoding and Evolution), ch 11 (Stream Processing)
> **Other refs** - Berryman & Ziegler, *Prompt Engineering for LLMs* (2024) Ch. 4 Designing LLM Applications, Ch. 5 Prompt Content (Retrieval-Augmented Generation), Ch. 7 Taming the Model (logprobs, LLMs for classification, choosing the model); Jurafsky & Martin, *Speech and Language Processing* (3rd ed. draft of 12 Jan 2025) Ch. 6 Vector Semantics and Embeddings (cosine), Ch. 14 Question Answering, Information Retrieval, and RAG (§14.1 information retrieval, §14.2 dense vectors, §14.3 answering questions with RAG, §14.4 evaluating QA); Lakshmanan, Robinson & Munn, *Machine Learning Design Patterns*, ch 2 (Data Representation Design Patterns, incl. Design Pattern 2: Embeddings), ch 5 (Design Patterns for Resilient Serving: Design Pattern 16 Stateless Serving Function, Design Pattern 20 Keyed Predictions), ch 6 (Reproducibility Design Patterns); Biswas & Talukdar, *Building Agentic AI Systems*, ch 10 (Common Use Cases and Applications: conversational agents); Richards & Ford, *Fundamentals of Software Architecture*, ch 4–5 (architecture characteristics). Huyen, *AI Engineering: Building Applications with Foundation Models* (2025) Ch. 2 Understanding Foundation Models (Structured Outputs), Ch. 4 Evaluate AI Systems (Model Selection, build versus buy), Ch. 6 RAG and Agents (RAG architecture, retrieval algorithms, retrieval optimization), Ch. 7 Finetuning (when to finetune, finetuning and RAG), Ch. 10 AI Engineering Architecture and User Feedback (context, guardrails, model router and gateway, caches). Web: Lewis et al., RAG https://arxiv.org/abs/2005.11401 · Claude tool use https://platform.claude.com/docs/en/agents-and-tools/tool-use/overview · Claude Agent SDK https://platform.claude.com/docs/en/agent-sdk/overview · OpenAI, *A practical guide to building agents* https://cdn.openai.com/business-guides-and-resources/a-practical-guide-to-building-agents.pdf · Berkeley LLM Agents F24 lectures on LlamaIndex, DSPy and grounding https://rdi.berkeley.edu/llm-agents/f24
> **Model course** - CS146S F25 Wk 8 (Automated UI and App Building) touches this only lightly (gap (c)); Berkeley CS294/194-196 F24 (enterprise agents and RAG/grounding; compound AI systems and DSPy, Omar Khattab)

---

## Learning goals

- Choose between a single call, a fixed workflow and an agent for an application feature.
- Get machine-readable output reliably: structured outputs, JSON Schema validation, retries.
- Build a RAG pipeline (chunking, embeddings, hybrid retrieval, reranking, citations) and
  evaluate retrieval separately from generation.
- Use prompt caching, streaming and batching for cost and latency.
- Treat prompts, schemas and indexes as versioned, evolvable artifacts.
- Serve, log and observe an LLM feature like any other production service.

## Key concepts

**Reliability, scalability, maintainability** (DDIA ch 1) apply unchanged. An LLM call is
a slow, costly, non-deterministic remote dependency that can fail, time out or return
malformed output. Design for: timeouts and retries with backoff, idempotent requests,
fallbacks (cheaper model, cached answer, "I don't know"), rate limits and budgets
(OWASP LLM10 Unbounded Consumption).

**Structured outputs.** Ask for JSON that matches a schema; use the provider's structured
output or a forced tool call where available; **validate** on receipt anyway (Pydantic,
System.Text.Json + schema) and treat model output as untrusted input (Unit 10, LLM05).
Keep schemas small and flat; enumerations beat free text for fields code branches on.

**Tool calling in apps.** The model proposes a call (name plus JSON arguments), your code
executes it with your authorization rules, and the result goes back as a tool result.
Authorization lives in your code, never in the prompt. The same loop as Unit 03, inside a
product.

**RAG** (Lewis et al. 2020): retrieve passages relevant to the query and condition the
generation on them, so answers can use private, current data and cite sources.
- *Chunking*: by structure (headings, functions) before fixed size; keep overlap modest;
  store source path and position for citations.
- *Embeddings* (MLDP DP 2): dense vectors where semantic similarity is cosine similarity
  $\cos(u,v) = \frac{u\cdot v}{\lVert u\rVert\,\lVert v\rVert}$. Re-embed everything when
  the embedding model changes; vectors from different models are not comparable.
- *Hybrid search*: combine lexical (BM25, an inverted index as in DDIA ch 3) with dense
  retrieval; identifiers, error codes and API names are lexical problems. Fuse rankings,
  e.g. reciprocal rank fusion $\text{RRF}(d) = \sum_r \frac{1}{k + \text{rank}_r(d)}$.
- *Reranking*: a cross-encoder or LLM reorders the top candidates.
- *Evaluate in two stages*: retrieval (recall@k of the gold passage) and generation
  (faithfulness to the retrieved text, answer correctness, citation validity).

**Compound AI systems and DSPy** (Berkeley F24): treat the app as a program of modules
(retrieve, generate, check) whose prompts can be optimized against a metric, rather than
hand-tuned strings.

**Caching, streaming, batching.** Prompt caching rewards a stable prefix (system prompt,
tool definitions, long documents) with the variable part last; any change in the prefix
invalidates the cache. Streaming improves perceived latency for chat UIs. Batch APIs trade
latency for cost on offline jobs; MLDP DP 20 (Keyed Predictions) has the client pass a key
with each input so batched or asynchronous outputs can be joined back to their requests.
Response caching keyed on normalized input avoids repeat calls.

**Stateless serving** (MLDP DP 16): wrap the model call in a stateless function behind an
API so it scales horizontally; keep conversation state in a store keyed by session.

**Encoding and evolution** (DDIA ch 4). Prompts, output schemas and stored embeddings are
data formats with readers and writers in different versions. Keep backward/forward
compatibility: add optional fields, never repurpose a field, version prompts and schemas
explicitly, and record the versions with every logged response.

**Streams** (DDIA ch 11): ingestion pipelines (change data capture into the index) keep RAG
fresh; event logs of requests feed evals and monitoring.

**Observability and reproducibility.** Log per request: prompt version, model id, retrieved
chunk ids, token counts, latency, cost, output, validation result. MLDP ch 6: pin versions
so a past answer can be reproduced and debugged. Feed failures back into the Unit 11 eval set.

## Common pitfalls

- Parsing free-form text with regexes instead of using structured output and validation.
- Chunking code or docs by character count, splitting functions and tables in half.
- Evaluating only final answers, so retrieval failures look like model failures.
- Mixing vectors from two embedding models in one index.
- Putting user-specific data in the cached prefix, or reordering it and losing cache hits.
- No budget on tokens or tool loops; one bad request runs up cost.
- Logging full prompts that contain personal data (log identifiers; `rules/security.md` #5).

## Code patterns

Validated structured answer with citations (Python, Pydantic):

```python
from pydantic import BaseModel, Field, ValidationError

class Answer(BaseModel):
    answer: str
    citations: list[str] = Field(min_length=1)    # source paths, e.g. "rules/11_evals.md#L40"
    confidence: float = Field(ge=0, le=1)

def parse(raw: str, allowed_sources: set[str]) -> Answer:
    a = Answer.model_validate_json(raw)            # raises ValidationError on bad shape
    if not set(a.citations) <= allowed_sources:
        raise ValueError("cited a passage that was not retrieved")
    return a
```

Reciprocal rank fusion of lexical and dense results:

```python
def rrf(*rankings: list[str], k: int = 60) -> list[str]:
    score: dict[str, float] = {}
    for ranking in rankings:
        for rank, doc in enumerate(ranking, start=1):
            score[doc] = score.get(doc, 0.0) + 1.0 / (k + rank)
    return sorted(score, key=score.get, reverse=True)
```

Retrieval recall@k against a gold set:

```python
def recall_at_k(gold: dict[str, str], retrieved: dict[str, list[str]], k: int) -> float:
    return sum(gold[q] in retrieved[q][:k] for q in gold) / len(gold)
```

## Self-check questions

1. When is a fixed workflow better than an agent for an application feature?
2. Why validate structured output even when the provider guarantees the schema?
3. Give two query types where lexical retrieval beats dense retrieval, and why.
4. What must you do to an index when you change embedding model, and why?
5. How do you tell whether a wrong RAG answer is a retrieval or a generation failure?
6. Which parts of a request should form the cached prefix, and what breaks the cache?
7. What does DDIA ch 4 teach about changing an output schema that clients already parse?
8. What do you log per request so a bad answer from last week can be reproduced?

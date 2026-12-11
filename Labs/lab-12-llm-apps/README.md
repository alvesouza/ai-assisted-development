# Lab 12 - An "ask the docs" assistant over this course repo

> **Unit rule file** - `rules/12_llm-apps.md`
> **Deck** - `Aula/class-12/class-12-llm-apps.pdf`
> **Language** - Python
> **Model-course link** - none mapped (gap (c) in the syllabus); Berkeley CS294/194-196 LLM Agents F24 lectures on LlamaIndex, DSPy and grounding https://rdi.berkeley.edu/llm-agents/f24. Optional extension, not mapped by the syllabus: CS146S Fall 2025 week8 *Multi-stack Web App Builds* https://github.com/mihail911/modern-software-dev-assignments/tree/master/week8

## Goal

Ship a small LLM feature the way a production team would: retrieval with citations, a
JSON-schema answer, an eval set, and a log of every request, so quality and cost can be
measured instead of guessed.

## Setup

- Hardware: any laptop; embeddings and a small vector index fit in memory.
- Python 3.11+. Model access: `ANTHROPIC_API_KEY` in `.env` (never committed); an
  embedding model (an API or a local `sentence-transformers` model; record which).
- Data: this repository's own text: `rules/*.md`, `Labs/*/README.md`, `Aula/COURSE.md`,
  `Map/*.md`. Exclude `.env`, `Livros/` and `NotebookLM/sources/` (copyrighted, gitignored).
- Cost: indexing is one-off; each question is one retrieval plus one model call.

## Tasks

1. Chunk the corpus (by Markdown heading, with a size cap and overlap); keep file path and
   heading as metadata.
2. Index with embeddings, plus BM25 for hybrid search (e.g. `rank_bm25`); merge with
   reciprocal rank fusion.
3. Answer with structured output: a JSON schema `{answer, citations: [{path, heading}],
   confidence}` enforced by the API's structured-output or tool-use mode; validate with
   `jsonschema` or Pydantic and retry once on failure.
4. Refuse when retrieval finds nothing relevant ("not in the course materials").
5. Log every request to `logs/requests.jsonl`: question, retrieved chunk ids and scores,
   prompt tokens, output tokens, latency, schema-valid flag, model id.
6. Eval set: 30 questions with gold answers and gold source files (include 5 whose answer
   is not in the repo). Reuse the Lab 11 harness for scoring.
7. Compare two retrieval settings (dense only vs hybrid) on the eval set.
8. Add prompt caching for the system prompt and measure the latency/token effect.

## Measurable target

| Metric | Dense only | Hybrid |
|---|---|---|
| Answer correct (judged against gold) / 30, with 95% bootstrap CI | measure it | measure it |
| Citation precision (cited paths that contain the answer) | measure it | measure it |
| Correct refusals / 5 unanswerable | measure it | measure it |
| Schema-valid responses / 30 | measure it | measure it |
| Median latency and tokens per request | measure it | measure it |

If you use an LLM judge for correctness, hand-grade 10 answers and report agreement with
the judge.

## Deliverable

`Labs/lab-12-llm-apps/`: `app/` (indexer, retriever, answerer, CLI), `schema.json`,
`eval/questions.jsonl`, `logs/` (sample only, no secrets), `RESULTS.md`, `transcript/`,
`REFLECTION.md` (300 words, without AI).

## Readings

- Kleppmann, *Designing Data-Intensive Applications*: ch 1 (Reliable, Scalable, and Maintainable Applications), ch 3 (Storage and Retrieval: indexes), ch 4 (Encoding and Evolution), ch 11 (Stream Processing).
- Lakshmanan, Robinson & Munn, *Machine Learning Design Patterns*: ch 2 (Data Representation Design Patterns, incl. Design Pattern 2: Embeddings), ch 5 (Design Pattern 16: Stateless Serving Function; 20: Keyed Predictions), ch 6 (Reproducibility Design Patterns).
- Biswas & Talukdar, *Building Agentic AI Systems*: ch 10 (Common Use Cases and Applications: conversational agents).
- Richards & Ford, *Fundamentals of Software Architecture*: ch 4–5 (Architecture Characteristics).
- Lewis et al., RAG https://arxiv.org/abs/2005.11401
- Claude tool use https://platform.claude.com/docs/en/agents-and-tools/tool-use/overview · Claude Agent SDK https://platform.claude.com/docs/en/agent-sdk/overview
- OpenAI, *A practical guide to building agents* https://cdn.openai.com/business-guides-and-resources/a-practical-guide-to-building-agents.pdf
- This repo's `rules/agent-integration.md` and `.claude/skills/agentapp/SKILL.md` (API shape, budgets, RAG, rollout).

## Standing rules (Brown Agentic Studio)

- Commit the agent transcript of every AI-assisted session in `transcript/`.
- Write `REFLECTION.md` (300 words) without AI help.
- The agent's tests pass your review before its code does.

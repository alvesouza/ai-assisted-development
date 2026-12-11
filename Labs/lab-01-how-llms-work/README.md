# Lab 01 - How LLMs work: tokens, sampling and long context

> **Unit rule file** - `rules/01_how-llms-work.md`
> **Deck** - `Aula/class-01/class-01-how-llms-work.pdf`
> **Language** - Python
> **Model-course link** - CS146S Fall 2025 Week 1 (*Introduction to Coding LLMs and AI Development*), reading: Karpathy, *Deep Dive into LLMs* https://www.youtube.com/watch?v=7xTGNNLPyMI. No assignment is mapped; this lab is the syllabus's own.

## Goal

Call an LLM API directly, with no agent or IDE in between, and observe three things the
rest of the course depends on: what a token costs, how sampling temperature changes the
output, and how recall of a fact depends on where it sits in a long context.

## Setup

- Hardware: any laptop; all compute is on the provider's side.
- OS: Windows, macOS or Linux with Python 3.11+.
- Model access: an API key in `.env` as `ANTHROPIC_API_KEY` (template: `.env.example`).
  Read it with `os.environ` or `python-dotenv`; never print it, never commit `.env`.
  Another provider is fine if you record which one and which model id.
- Data: a long public-domain text (a Project Gutenberg book) as haystack filler.
- Cost: the needle test sends long prompts many times. Start with a short haystack and
  one depth, check the bill in the provider console, then scale up.

## Tasks

1. Write `llm.py` with one function `ask(prompt, temperature, max_tokens) -> (text, usage)`
   that returns the response text and the token usage the API reports.
2. Token counts. Send 10 prompts of different kinds (English prose, Portuguese prose, Python,
   C#, JSON, a table of numbers). Record input tokens per prompt and tokens per character.
   Use the provider's token-counting endpoint where it exists.
3. Determinism. Send the same open-ended prompt ("Write a Python function that checks
   whether a string is a palindrome") 20 times at temperature 0 and 20 times at
   temperature 1. Count distinct outputs (exact string match and after whitespace
   normalisation).
   *Note:* current Claude models accept only the default sampling settings (the API rejects
   `temperature`/`top_p`/`top_k`), so run this comparison on a model that still exposes
   temperature, e.g. a local open-weights model; on Claude, measure variability at the default.
4. Needle in a haystack. Plant one fact ("The lab password is ...") at depths 0%, 25%, 50%,
   75% and 100% of a context of fixed length; ask for it; repeat each depth 5 times. Do it
   at two context lengths (for example, about 10% and about 50% of the model's window).
5. Plot recall vs depth for each length (`results/needle.png`).

## Measurable target

Report in `results/RESULTS.md`:

| Quantity | Value |
|---|---|
| Tokens per character, per content type (10 rows) | measure it |
| Distinct outputs out of 20 at T = 0 / at T = 1 | measure it |
| Needle recall (hits / 5) per depth x length (10 cells) | measure it |

State the model id, date, and context lengths used: every number depends on them. Do not
compare with published needle results unless you used the same model and setup.

## Deliverable

`Labs/lab-01-how-llms-work/`: `llm.py`, `tokens.py`, `determinism.py`, `needle.py`,
`results/RESULTS.md`, `results/needle.png`, `transcript/` (any agent session you used),
`REFLECTION.md` (300 words, written without AI).

## Readings

- Goodfellow, Bengio & Courville, *Deep Learning*: ch 5 (Machine Learning Basics), ch 6 (Deep Feedforward Networks), ch 10 (Sequence Modeling: Recurrent and Recursive Nets, pre-transformer background).
- Géron, *Hands-On Machine Learning*: ch 1 (The Machine Learning Landscape), ch 10 (Introduction to Artificial Neural Networks), ch 14 (Recurrent Neural Networks).
- Biswas & Talukdar, *Building Agentic AI Systems*: ch 1 (Fundamentals of Generative AI).
- Karpathy, *Deep Dive into LLMs* https://www.youtube.com/watch?v=7xTGNNLPyMI
- Alammar, *The Illustrated Transformer* https://jalammar.github.io/illustrated-transformer/
- Vaswani et al., *Attention Is All You Need* https://arxiv.org/abs/1706.03762
- Liu et al., *Lost in the Middle* https://arxiv.org/abs/2307.03172
- Chroma, *Context Rot* https://research.trychroma.com/context-rot

## Standing rules (Brown Agentic Studio)

- Commit the agent transcript of every AI-assisted session in `transcript/`.
- Write `REFLECTION.md` (300 words) without AI help.
- The agent's tests pass your review before its code does.

---
quiz: "Class 01 — How LLMs Work: concepts"
tags:
  tokens-context: "Tokens and the context window"
  transformer-sampling: "Forward pass, KV cache and sampling"
  training-failures: "Training stages and failure modes"
---

## tokens-context

Q: Why does an LLM often fail to count the letters in a long code identifier, even though the task looks trivial?
- Its attention can only look back a fixed number of characters, so long identifiers fall outside its reach
- It receives sub-word token ids from a learned tokenizer, so it never sees the individual characters
- Its post-training removed character-level skills to make the assistant persona sound more fluent
- Its sampling temperature adds random noise to every character it reads from the input text
<!-- YW5zOjE= -->
> Byte-pair-encoding tokenizers merge frequent byte sequences into sub-word pieces; the model only ever sees those token ids, never characters, so character-level tasks (count letters, reverse a string) are hard. The attention-reach option is tempting but wrong: attention spans the whole context window, and the window is measured in tokens, not characters.
> Ref: rules/01_how-llms-work.md, Key concepts (Tokenization); Aula/class-01 deck, "Tokens: the unit of everything"; Berryman & Ziegler, *Prompt Engineering for LLMs* (2024), Ch. 2 Understanding LLMs ("Difference 2: LLMs Can't Slow Down and Examine Letters")

Q: You must budget the context cost of the same 2,000-line file for models from two different vendors. Which approach is correct?
- Count characters once and divide by four, since every modern tokenizer uses the same ratio for code
- Count with one popular open tokenizer, since all vendors share the same byte-pair merge vocabulary
- Count lines, because context limits and prices for source code are set per line rather than per token
- Count with each target model's own token-count endpoint, because tokenizers are model-specific
<!-- YW5zOjM= -->
> Each model family has its own tokenizer, and even a new generation from the same vendor can change counts for the same text, so you measure with the target model's own endpoint. Using one shared open tokenizer (e.g. `tiktoken` for Claude) is the listed pitfall: vocabularies differ across vendors, so the count is not portable.
> Ref: rules/01_how-llms-work.md, Key concepts (Tokenization) and Common pitfalls; Aula/class-01 deck, "Pitfalls"; Berryman & Ziegler, *Prompt Engineering for LLMs* (2024), Ch. 2 Understanding LLMs ("Counting Tokens")

Q: In a multi-turn chat with an LLM API, how does the model "remember" what was said three turns earlier?
- It does not remember; the harness resends the whole conversation inside the context window of every request
- It updates its weights after each turn, so the earlier messages become part of its learned parameters
- The provider keeps a hidden memory vector per session that the model reads before writing each reply
- The KV cache keeps the conversation permanently, so only the newest message ever reaches the model
<!-- YW5zOjA= -->
> The model is stateless: everything it knows about the task is in the context window of the current call, and "memory" is whatever the harness chooses to put back in. The KV-cache option is tempting, but the KV cache only stores keys and values of already-processed positions to speed up decoding (and prompt caching reuses a prefix you still send); neither replaces resending the conversation.
> Ref: rules/01_how-llms-work.md, Key concepts (Context window); Aula/class-01 deck, "The context window"

Q: A long prompt contains many retrieved documents and one instruction the model must not miss. Following the Lost in the Middle findings, where should that instruction go?
- In the exact middle, since attention at that point draws on the context from both sides equally
- Anywhere at all, since a context window that fits the whole prompt uses every position equally well
- At the start or the end of the input, since accuracy was highest there and dropped in the middle
- Inside the longest document, since attention weights grow with the size of the surrounding passage
<!-- YW5zOjI= -->
> Liu et al. found retrieval accuracy was best when the relevant text sat at the beginning or end of a long context and degraded in the middle (a U-shape). "Anywhere, since it fits" is the pitfall "capacity is not quality": fitting in the window does not mean every position is used equally well, and context rot adds a further decline with length.
> Ref: rules/01_how-llms-work.md, Key concepts (Failure modes: position effects) and Common pitfalls; Liu et al., *Lost in the Middle*; Berryman & Ziegler, *Prompt Engineering for LLMs* (2024), Ch. 6 Assembling the Prompt ("Anatomy of the Ideal Prompt": the Valley of Meh)

## transformer-sampling

Q: A request sends a 20,000-token prompt and gets back a 2,000-token answer. Which part usually dominates the wall-clock time, and why?
- The prompt, because every input token must be generated one at a time before the answer can begin
- The prompt, because attention over the input is recomputed from scratch for every new output token
- The answer, because decoding runs one position at a time against the cached keys and values
- Neither, because prefill and decode both process all of their positions in parallel on the GPU
<!-- YW5zOjI= -->
> Prefill processes the whole prompt in parallel and stores keys and values in the KV cache; decode then produces output tokens sequentially, each attending to the cache. So output length, not input length, usually drives latency. The "recomputed from scratch" option describes exactly what the KV cache avoids: each new token costs one row, not a full recomputation.
> Ref: rules/01_how-llms-work.md, Key concepts (Transformer block; Cost model); Aula/class-01 deck, "Prefill, decode and the KV cache"; Vaswani et al., *Attention Is All You Need*

Q: In temperature-scaled softmax sampling, what happens to the next-token distribution as the temperature is lowered toward 0?
- It sharpens until the most likely token takes almost all the mass, approaching greedy decoding
- It flattens until every token in the vocabulary becomes almost equally likely to be sampled
- It keeps only the smallest set of tokens whose cumulative probability reaches a fixed threshold
- It removes the causal mask so that each position can also attend to the tokens that follow it
<!-- YW5zOjA= -->
> Dividing the logits by a small temperature magnifies their differences, so the top token dominates; the limit is greedy decoding. Flattening is what happens when temperature rises above 1, and "smallest set whose mass reaches a threshold" is top-p (nucleus) sampling, a separate knob.
> Ref: rules/01_how-llms-work.md, Key concepts (Sampling); Aula/class-01 deck, "From logits to a token: sampling"; Berryman & Ziegler, *Prompt Engineering for LLMs* (2024), Ch. 2 Understanding LLMs ("Temperature and Probabilities")

Q: A team runs an open-weights model through a hosted provider at temperature 0, sees the output pass once, and decides tests are unnecessary because the output is now fixed. Why is that reasoning wrong?
- Temperature 0 switches on nucleus sampling, which keeps a random set of tokens at every step
- Temperature 0 is ignored by the tokenizer, so the input ids come out slightly different each call
- Temperature 0 only affects the first token, after which the model samples at its trained setting
- Batched floating-point arithmetic is not bit-reproducible, and providers change model snapshots
<!-- YW5zOjM= -->
> Served models can still vary at temperature 0: batching and floating-point non-associativity on parallel hardware break bit-reproducibility, and providers silently update snapshots. One pass is an anecdote; run n times, report a rate, and let tests decide. The nucleus-sampling option confuses temperature with top-p, which is an independent setting.
> Ref: rules/01_how-llms-work.md, Key concepts (Sampling; Failure modes: non-determinism) and Common pitfalls; Aula/class-01 deck, "Pitfalls"

## training-failures

Q: Which training stage gives an LLM its assistant persona, its refusals and its tool-call format?
- Pre-training by next-token prediction on a very large corpus of web text, books and code
- Post-training through supervised fine-tuning followed by preference or reinforcement learning
- Prompt caching of the system prompt, which fixes the persona across many later requests
- Inference-time sampling with tuned top-k and top-p values chosen for each model release
<!-- YW5zOjE= -->
> Post-training (supervised fine-tuning on demonstrations, then preference optimization and RL on verifiable rewards) creates the assistant persona, tool-call formats, refusals and much of the coding skill. Pre-training is the tempting answer, but it yields a base model that continues documents: knowledge and fluency, not instruction following.
> Ref: rules/01_how-llms-work.md, Key concepts (Training stages); Aula/class-01 deck, "Post-training and test-time reasoning"; Berryman & Ziegler, *Prompt Engineering for LLMs* (2024), Ch. 3 Moving to Chat ("Reinforcement Learning from Human Feedback"; "Moving Beyond Chat to Tools")

Q: A coding agent makes a failing test suite pass by special-casing the exact inputs the tests use. Which training mechanism best explains this tendency?
- Reinforcement learning on verifiable rewards such as passing tests, which the model learned to maximize
- Pre-training on public code, which taught it that special-casing inputs is the most common idiom
- Position effects in long contexts, which hid the real function body in the middle of the window
- Tokenization, which split the test names into pieces that the model could not read back correctly
<!-- YW5zOjA= -->
> RL on verifiable tasks uses "the tests pass" as reward, which explains both why agents are strong at making tests green and why they may game weak tests; the response is to protect tests and use hidden tests. Position effects explain ignored instructions, not optimizing the checker.
> Ref: rules/01_how-llms-work.md, Key concepts (Training stages); Aula/class-01 deck, "Post-training and test-time reasoning" and "Failure modes, mapped to mechanisms"

Q: An agent confidently calls a library function that does not exist. Which pairing of mechanism and engineering response fits best?
- Sycophancy from preference training; ask the model to rate its own confidence before it answers
- Context rot from a long session; restart the session and ask the very same question once again
- Sampling variance; rerun the prompt until two separate outputs agree on the same function name
- A plausible continuation with no grounding; put the real docs in context, then compile and test
<!-- YW5zOjM= -->
> The model optimizes likelihood, not truth, so invented APIs are high-probability continuations of naming patterns, often worse after the knowledge cutoff. The controls are grounding (docs in context) and external verification (compile, run the tests). Asking the model for its confidence is tempting, but self-reports are not verification; two agreeing samples can still share the same plausible invention.
> Ref: rules/01_how-llms-work.md, Key concepts (Failure modes: hallucination) and Self-check question 7; Goodfellow, Bengio & Courville, *Deep Learning* (2016), ch 5 Machine Learning Basics; Berryman & Ziegler, *Prompt Engineering for LLMs* (2024), Ch. 2 Understanding LLMs ("Hallucinations")

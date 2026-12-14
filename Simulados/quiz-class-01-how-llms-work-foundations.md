---
quiz: "Class 01 — How LLMs Work: foundations"
tags:
  foundations: "Foundations: the problem, what solved means, and how we know"
  formal-setup: "Formal definition of the problem"
  conditions: "Correctness and acceptance conditions"
  assumptions: "Working assumptions and what each one buys"
  formal-results: "How results are stated formally"
  empirics: "How results are measured and tested"
---

## foundations

Q: A language model is defined as $p_\theta(x_1,\dots,x_T)=\prod_{t}p_\theta(x_t\mid x_{<t})$ and trained by minimizing $\mathcal{L}(\theta)=-\sum_t \log p_\theta(x_t\mid x_{<t})$ over a corpus. What does this objective reward, and what follows for code the model writes?
- It rewards factual accuracy on the corpus, so code that reads fluently has already been checked against the library it calls
- It rewards passing the unit tests that appear in the corpus, so generated code passes tests by construction whenever tests exist
- It rewards storing the corpus verbatim, so a correct answer is returned whenever the same problem appeared anywhere in training
- It rewards high probability on the corpus's next tokens, so fluent code is likely rather than verified, and must be run to be trusted
<!-- YW5zOjM= -->
> The pre-training objective is maximum likelihood of the next token: the model learns what is *likely* in the corpus, not what is *true*. That is the mechanism behind hallucinated APIs and package names. "Tests pass" as a reward appears only in post-training on verifiable tasks, and even then the model reconstructs rather than looks up. Without an external check (compile, run, tests) correctness is never established.
> Ref: rules/01_how-llms-work.md, Key concepts (Autoregressive language model; Failure modes); Aula/class-01 deck, "Definition 3: training objective, cross-entropy, perplexity" and "Pre-training is maximum likelihood (Goodfellow §5.5)"; Jurafsky & Martin, *Speech and Language Processing* (3rd ed. draft, 2025), Ch. 10 Large Language Models (§10.3 pretraining)

Q: A language model with parameters $\theta$ is written $p_\theta(x_1,\dots,x_T)=\prod_{t=1}^{T}p_\theta(x_t\mid x_{<t})$, with $x_{<t}=(x_1,\dots,x_{t-1})$. Which part of this definition is a modelling assumption, and which part is not?
- The product form is the assumption, valid only if each token is independent of the others; sharing one network is a convenience
- The product form is an identity that every distribution over sequences obeys; the assumption is one network for every conditional
- The product form is the assumption, valid only for a first-order Markov chain; conditioning on all of $x_{<t}$ is an approximation
- The product form is an identity only once training has converged; the assumption is that the corpus holds no repeated sequences
<!-- YW5zOjE= -->
> The factorization is the chain rule of probability: *any* distribution over token sequences can be written this way, so it assumes nothing. The modelling choice is that one network with parameters $\theta$ computes every conditional $p_\theta(\cdot\mid x_{<t})$, a vector over the vocabulary, for any prefix. That choice is what buys generation as a loop (draw $x_{n+1}$, append, repeat) and training on all positions at once. Independence would drop the conditioning altogether and a first-order Markov chain would keep only $x_{t-1}$; neither is what the formula says, and the identity does not depend on training.
> Ref: rules/01_how-llms-work.md, Key concepts (Autoregressive language model); Aula/class-01 deck, "Definition 2: autoregressive language model" and "From the last hidden state to a distribution"; Jurafsky & Martin, *Speech and Language Processing* (3rd ed. draft, 2025), Ch. 3 N-gram Language Models

## formal-setup

Q: Logits $z_i$ over the vocabulary $V$ become probabilities $p_i(T)=\exp(z_i/T)/\sum_j\exp(z_j/T)$, with temperature $T>0$. What are the two limits?
- $T\to 0$ puts all the mass on the token $\arg\max_i z_i$ (greedy); a large $T$ pushes every $p_i$ toward the uniform $1/|V|$
- $T\to 0$ spreads the mass toward the uniform $1/|V|$; a large $T$ puts all the mass on the token $\arg\max_i z_i$
- $T\to 0$ leaves every $p_i$ equal to the trained softmax; a large $T$ sets every $p_i$ to zero except the top-$k$ tokens
- $T\to 0$ puts all the mass on the token $\arg\max_i z_i$; a large $T$ puts all the mass on the least likely token $\arg\min_i z_i$
<!-- YW5zOjA= -->
> Dividing logits by a small $T$ magnifies their gaps, so the largest one takes all the mass: greedy decoding. Dividing by a large $T$ shrinks the gaps toward zero, so $\exp(z_i/T)\to 1$ for all $i$ and the distribution flattens to uniform; it never inverts the ranking. Top-$k$ is a separate truncation rule, not a temperature limit.
> Ref: rules/01_how-llms-work.md, Key concepts (Sampling); Aula/class-01 deck, "From logits to a token: sampling" and "Proposition: the two temperature limits"; Jurafsky & Martin, *Speech and Language Processing* (3rd ed. draft, 2025), Ch. 10 Large Language Models (§10.2 sampling); Berryman & Ziegler, *Prompt Engineering for LLMs* (2024), Ch. 2 Understanding LLMs ("Temperature and Probabilities")

Q: Scaled dot-product attention is $\mathrm{softmax}(QK^\top/\sqrt{d_k}+M)V$ in a decoder language model. Which definition of $M$ is correct, and what does it buy?
- $M_{ij}=-\infty$ for $j<i$ and $0$ otherwise, so position $i$ attends only to later positions and can plan the rest of the reply
- $M_{ij}=-\infty$ for $|i-j|>w$ and $0$ otherwise, so each position sees a fixed window $w$ and the cost stays linear in $n$
- $M_{ij}=-\infty$ for $j>i$ and $0$ otherwise, so position $i$ attends only to $j\le i$ and cannot read the token it must predict
- $M_{ij}=1/\sqrt{d_k}$ for every $i,j$, so the dot products are rescaled once more and the softmax does not saturate on long inputs
<!-- YW5zOjI= -->
> $M$ is the causal mask: entries above the diagonal are $-\infty$, so after the softmax they get zero weight. This is what makes next-token training honest (position $i$ cannot see $x_{i+1}$) and what makes generation one token at a time. The $1/\sqrt{d_k}$ scaling is already inside the fraction; a sliding window is a different architecture, not the definition of the causal mask.
> Ref: rules/01_how-llms-work.md, Key concepts (Transformer block); Aula/class-01 deck, "Self-attention, step 2: the formula" and "The causal mask: what it guarantees"; Jurafsky & Martin, *Speech and Language Processing* (3rd ed. draft, 2025), Ch. 9 The Transformer

## conditions

Q: Given that a model optimizes likelihood and that its output varies from run to run, under which condition does the course accept generated code as correct?
- When an external oracle confirms it (compile, tests, docs in context), judged as a pass rate over repeated runs
- When the model, asked to review its own answer, states with high confidence that the code is correct and complete
- When the sample was drawn at temperature 0, since greedy decoding returns the most likely and so the correct program
- When the code calls library functions by exact name (a sign they were read from docs), since names come from real APIs
<!-- YW5zOjA= -->
> Acceptance needs a check outside the model: the compiler, the tests, the documentation placed in context. Because outputs are samples, the check is a rate over $n$ runs, not one success. Self-assessment is shaped by preference training (sycophancy, confident wrong answers); greedy output is the most *likely*, not the most *correct*; and invented names look exactly like real ones.
> Ref: rules/01_how-llms-work.md, Key concepts (Failure modes); Aula/class-01 deck, "Failure modes, mapped to mechanisms" and "Misconception 1: “the model looks things up”"; Huyen, *AI Engineering* (2025), Ch. 3 Evaluation Methodology (functional correctness)

Q: Claim: two calls to a served API with the same prompt at temperature 0 return identical text. Which conditions would the claim need, and do they hold?
- The same tokenizer and the same `max_tokens`; both always hold on a served API, so the identical text is guaranteed once $T=0$ is set
- The same user and the same session; the provider caches each reply per session, so the claim holds within one session and fails across
- Bit-identical arithmetic and the same model snapshot; batched GPU floating point is not associative and snapshots change, so both can fail
- The same `top_p` and `top_k`; these default to $1$ and $|V|$, so the claim fails only when a user overrides one of the two defaults
<!-- YW5zOjI= -->
> At $T=0$ decoding is greedy in principle, but the argmax is taken over logits computed by batched, parallel floating-point arithmetic, which is not bit-reproducible, and providers can silently update the model. So the claim's conditions fail in practice (and current Claude models reject a `temperature` parameter altogether, so "set it to 0" is not even available there): treat outputs as samples and rely on tests, retries and pinned versions.
> Ref: rules/01_how-llms-work.md, Key concepts (Sampling); Aula/class-01 deck, "Why “temperature 0” is not determinism" and "Misconception 2: “temperature 0 makes it reproducible”"

## assumptions

Q: Harness design for an LLM assumes the model is stateless between API calls. What does this assumption imply for each request?
- Each request must carry the system prompt, tools, history and files the step needs; "memory" is what the harness puts back
- The provider keeps each conversation's KV cache forever, so later requests need only the newest user message to stay correct
- The model forgets its training between calls, so library knowledge has to be re-taught by pasting full docs into every request
- Requests in one session share hidden state, so the order in which they are sent changes the answer that each of them returns
<!-- YW5zOjA= -->
> Statelessness is what puts the harness in control: the model sees exactly what the request carries. Drop the assumption (believe it "remembers") and facts the step needs go missing from the window. Training knowledge lives in the weights and persists; prompt caching is a cost and latency optimization on a repeated prefix, not memory, and the full prefix is still sent.
> Ref: rules/01_how-llms-work.md, Key concepts (Context window); Aula/class-01 deck, "Definition 4: the context window and statelessness" and "Working assumptions, and what each one buys"

Q: A cost estimate for a Claude-based tool counts tokens with `tiktoken`, OpenAI's tokenizer. Which assumption does this make, and what breaks?
- That tokens equal words; they do for English, so the count is exact as long as the text is prose with no code or numbers in it
- That input and output tokens cost the same; they do, so only the total count matters and the choice of tokenizer is irrelevant
- That tokenizers are portable across vendors; they are model-specific, so the cost and fit-in-window checks can be wrong
- That counts are stable across model generations; they are, so a count made once can be cached and reused for any later model
<!-- YW5zOjI= -->
> Tokenizers are learned and model-specific, and even a new generation from the same vendor can change counts for the same text. Since limits, prices and latency are all in tokens, a count from the wrong tokenizer mis-estimates all three. The fix is the provider's own count endpoint. Output tokens are usually priced higher than input tokens, and code and non-English text split into more tokens per word.
> Ref: rules/01_how-llms-work.md, Key concepts (Tokenization) and Common pitfalls; Aula/class-01 deck, "Tokens: consequences you can act on" and "Measuring tokens per character"; Berryman & Ziegler, *Prompt Engineering for LLMs* (2024), Ch. 2 Understanding LLMs ("Counting Tokens")

## formal-results

Q: Which statement of the *Lost in the Middle* finding (Liu et al., 2023) is correct and complete?
- For any task and model, accuracy falls linearly with the relevant passage's distance from the end of the input, at any length
- On multi-document QA, accuracy depended only on total input length; the passage's position had no effect once it was present
- On multi-document QA, accuracy was highest when the relevant passage sat in the middle, where attention weight concentrates
- On multi-document QA, with the relevant passage present, accuracy was highest at the start or end and dropped in the middle
<!-- YW5zOjM= -->
> The result has a scope (multi-document QA, the models tested), a hypothesis (the relevant passage *is* in the input) and a shape (U-curve in position). Overstating it as "any task, linear decay" drops the scope; "only length matters" confuses it with *context rot*, a separate finding about length. Practical reading: put the key instruction at the start or end, not in the middle.
> Ref: rules/01_how-llms-work.md, Key concepts (Failure modes: position effects); Aula/class-01 deck, "Position effects and context rot"

Q: A request has a prompt of $n$ tokens and a reply of $m$ tokens, served with a KV cache. Which statement about where the time goes is correct?
- Each of the $m$ decode steps recomputes attention over all $n+m$ positions from scratch, so prompt length dominates wall time
- Prefill and decode are both one position at a time, so latency grows with $n+m$ at the same cost per token in either phase
- The KV cache stores past queries, so each decode step skips attention entirely and costs about as much as one MLP pass alone
- Prefill handles the $n$ prompt positions in parallel once; each of the $m$ decode steps runs one position on cached keys and values
<!-- YW5zOjM= -->
> The statement has two parts. Prefill is parallel over the prompt and stores keys and values (not queries) in the cache. Decode is sequential: each new token is one position attending to the cache, so the $m$ sequential steps, not the $n$ prompt tokens, usually dominate wall time. That is why long outputs cost more time than long inputs.
> Ref: rules/01_how-llms-work.md, Key concepts (Transformer block; Cost model); Aula/class-01 deck, "Prefill, decode and the KV cache" and "Prefill vs decode on a timeline"; Huyen, *AI Engineering* (2025), Ch. 9 Inference Optimization

## empirics

Q: An engineer wants to know whether a prompt reliably yields code that passes a test suite. Which measurement design fits the course?
- Run the prompt once at temperature 0 and, if the code passes, report the prompt as reliable since greedy output repeats exactly
- Run the prompt $n$ times and report the share of runs whose code passes, with a 95% interval, treating one success as an anecdote
- Run the prompt $n$ times and report the most frequent output, since the mode of the samples is the code returned in real use
- Ask the model to rate its own code from 1 to 10 on each run and accept the prompt when the mean rating across runs exceeds 8
<!-- YW5zOjE= -->
> Variance is a property of the system, so the quantity to estimate is a success probability, and the estimator is the pass rate $\hat p=k/n$ over $n$ runs. The interval (Wilson, in the deck) says how far a small $n$ (20 in the lab) limits the claim. Temperature 0 does not repeat exactly on a served API; the modal output says nothing about pass rate; self-ratings are not an oracle.
> Ref: rules/01_how-llms-work.md, Key concepts (Sampling); Aula/class-01 deck, "Measuring variability and pass rates" and "Lab brief"

Q: A needle-in-a-haystack probe plants one fact at relative depth $d\in[0,1]$ of a filler context and varies both $d$ and the total length $L$. What does crossing the two factors separate, and what is a threat to the conclusion?
- A tokenizer effect in $d$ from a sampling effect in $L$; the needle's wording cannot matter, since only its depth changes per run
- A position effect in $d$ from a length effect in $L$; a needle unlike the filler is easier to find than a look-alike distractor
- A training-stage effect in $d$ from a cutoff effect in $L$; the threat is that the filler may be newer than the training cutoff
- A cost effect in $d$ from a latency effect in $L$; the threat is that cached prefixes are billed at a lower price per input token
<!-- YW5zOjE= -->
> Varying depth at fixed length isolates the position effect (*Lost in the Middle*); varying length at fixed depth isolates context rot. Crossing them separates the two. The main threat is external validity: the deck notes that distractors that look relevant hurt more than unrelated filler, so an obvious needle in unrelated filler overstates real retrieval accuracy.
> Ref: rules/01_how-llms-work.md, Code patterns (needle-in-a-haystack); Aula/class-01 deck, "Measuring position effects (needle in a haystack)" and "Code 5: needle-in-a-haystack probe"

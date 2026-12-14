---
quiz: "Class 01 — How LLMs Work: concepts"
tags:
  foundations: "Foundations: definitions, measures and the guarantees behind them"
  tokens-attention: "Tokens and attention"
  cache-cost: "KV cache, prompt caching and cost"
  training-failures: "Training stages and failure modes"
---

## foundations

Q: The average cross-entropy of a model on a held-out token sequence $x_{1:T}$ is $\mathcal{L}=-\frac{1}{T}\sum_{t}\log p_\theta(x_t\mid x_{<t})$, and perplexity is $\mathrm{PPL}=\exp(\mathcal{L})$. Model B has a lower perplexity than model A on a held-out Python file. What does this result establish?
- That B writes more correct Python, since a lower loss on code means that fewer of its generated programs fail their tests
- That B predicts this text better, on average as unsure as a uniform pick among fewer tokens; correctness needs tests
- That B memorized the file in pre-training, since perplexity can only drop below that of A on text seen during its training
- That B is cheaper to serve on this file, since perplexity counts how many tokens the model needs per character of its input
<!-- YW5zOjE= -->
> Perplexity is a measure of likelihood: $\mathrm{PPL}=k$ means the model is, on average, as uncertain as a uniform choice among $k$ tokens. Nothing in $\mathcal{L}$ mentions truth, tests or compilers, so a lower perplexity says B predicts *this text* better and nothing about whether B writes correct code; correctness is measured by executing tests (pass@$k$, Class 07). Memorization is a contamination threat, not something a lower perplexity implies, and tokens per character is a property of the tokenizer, not of the loss.
> Ref: rules/01_how-llms-work.md, Key concepts (Autoregressive language model); Aula/class-01 deck, "Definition 3: training objective, cross-entropy, perplexity", "Worked example 4: cross-entropy and perplexity" and "What benchmarks measure, and what they do not"; Jurafsky & Martin, *Speech and Language Processing* (3rd ed. draft, 2025), Ch. 3 N-gram Language Models; Huyen, *AI Engineering* (2025), Ch. 3 Evaluation Methodology

Q: For one API call, let $n_{\text{in}}$ be the prompt tokens, $n_{\text{out}}$ the generated tokens and $n_{\max}$ the model's context window. Which statement of the window constraint, and of what it implies for a multi-turn agent session, is correct?
- $n_{\text{in}}\le n_{\max}$, with $n_{\text{out}}$ budgeted apart; turns pile up on the server, so each call only has to fit the newest message
- $n_{\text{in}}+n_{\text{out}}\le n_{\max}$ summed over all calls of the session, since the server keeps every earlier turn in one shared window
- $n_{\text{out}}\le n_{\max}$ only, since the prompt is folded into the KV cache before decoding and then stops counting against the window
- $n_{\text{in}}+n_{\text{out}}\le n_{\max}$ per call; the model is stateless, so the harness re-sends history and $n_{\text{in}}$ grows
<!-- YW5zOjM= -->
> The window bounds input plus output of a single call. Because a call is a pure function of its input tokens, "conversation" exists only because the harness re-sends it, so $n_{\text{in}}$ grows turn after turn until the harness compacts or clears it. The KV cache is an internal speed-up of one call, not a way to stop counting the prompt; and no server-side shared window accumulates turns on the APIs the course uses.
> Ref: rules/01_how-llms-work.md, Key concepts (Context window); Aula/class-01 deck, "Definition 4: the context window and statelessness" and "The context window as a budget"; Huyen, *AI Engineering* (2025), Ch. 5 Prompt Engineering (context length and efficiency)

Q: With the causal mask $M_{ij}=-\infty$ for $j>i$ (and $0$ otherwise), the output of every layer at position $i$ depends on the tokens $x_1,\dots,x_i$ only. Why is this no-look-ahead property what makes a KV cache correct during generation?
- Appending token $x_{t+1}$ leaves the keys and values of rows $1,\dots,t$ unchanged, so they can be computed once and reused
- Appending token $x_{t+1}$ changes only the queries of rows $1,\dots,t$, so their keys and values never need to be recomputed
- Appending token $x_{t+1}$ rescales every stored score by $1/\sqrt{d_k}$ again, so the cached rows stay at unit variance
- Appending token $x_{t+1}$ makes every earlier row attend to it, so storing the old rows saves recomputing the mask itself
<!-- YW5zOjA= -->
> The proof is by induction on layers: attention gives weight $e^{-\infty}=0$ to every $j>i$, and the MLP and residual act row by row, so row $i$ never sees later tokens. Hence the keys and values of earlier rows do not change when a token is appended, and storing them is exact, not an approximation. Earlier queries do not change either, and earlier rows do *not* attend to the new token; that is the point. Without the mask every appended token would alter all earlier rows and a cache would be stale.
> Ref: rules/01_how-llms-work.md, Key concepts (Transformer block); Aula/class-01 deck, "The causal mask: what it guarantees" and "Cost of generation with and without a KV cache"; Jurafsky & Martin, *Speech and Language Processing* (3rd ed. draft, 2025), Ch. 9 The Transformer

## tokens-attention

Q: Why does an LLM often fail to count the letters in a long code identifier, even though the task looks trivial?
- Its attention can only look back a fixed number of characters, so long identifiers fall outside its reach
- Its post-training removed character-level skills to make the assistant persona sound more fluent
- It receives sub-word token ids from a learned tokenizer, so it never sees the individual characters
- Its sampling temperature adds random noise to every character it reads from the input text
<!-- YW5zOjI= -->
> Byte-pair-encoding tokenizers merge frequent byte sequences into sub-word pieces; the model only ever sees those token ids, never characters, so character-level tasks (count letters, reverse a string) are hard. The control is to delegate to code the model writes and runs (`s.count("r")`). The attention-reach option is tempting but wrong: attention spans the whole context window, and the window is measured in tokens, not characters.
> Ref: rules/01_how-llms-work.md, Key concepts (Tokenization); Aula/class-01 deck, "Tokens: consequences you can act on" and "Failure modes, mapped to mechanisms"; Jurafsky & Martin, *Speech and Language Processing* (3rd ed. draft, 2025), §2.5 Word and Subword Tokenization; Berryman & Ziegler, *Prompt Engineering for LLMs* (2024), Ch. 2 Understanding LLMs ("Difference 2: LLMs Can't Slow Down and Examine Letters")

Q: Byte-pair encoding is trained by counting adjacent symbol pairs (weighted by word frequency), merging the most frequent pair into a new symbol, and repeating $m$ times. Two teams train BPE on the same corpus with the same $m$ and end up with different vocabularies. Which explanation fits the algorithm?
- Some steps had tied pair counts and the teams broke the ties by different rules, so their ordered merge lists diverged
- BPE draws the pair to merge at random in proportion to its count, so two runs on one corpus differ by chance alone
- BPE merges pairs by meaning rather than by count, and the two teams ranked meanings with two different dictionaries
- BPE halts at the first pair whose count falls below a cut-off, and the two teams picked two different cut-off values
<!-- YW5zOjA= -->
> Training is deterministic: count, take the most frequent pair, merge, repeat; the ordered list of merges *is* the tokenizer. On the classic toy corpus the first merge is a three-way tie at 9 (`e s`, `s t`, `t </w>`), so the tie-break rule decides, and every later merge depends on the earlier ones. Frequency, not meaning, decides the split, and with $m$ fixed there is no cut-off. The practical lesson is the same as for vendors: two tokenizers can split the same text differently, so count with the target model's own endpoint.
> Ref: rules/01_how-llms-work.md, Key concepts (Tokenization); Aula/class-01 deck, "Byte-pair encoding: the training algorithm" and "BPE trace on the classic toy corpus"; Jurafsky & Martin, *Speech and Language Processing* (3rd ed. draft, 2025), §2.5 Word and Subword Tokenization

Q: In scaled dot-product attention the score of a query $q$ for a key $k$ is $q^\top k/\sqrt{d_k}$, with $q,k\in\mathbb{R}^{d_k}$. Assume the components of $q$ and $k$ are independent with mean $0$ and variance $1$. What is $\mathrm{Var}(q^\top k)$, and what does the division by $\sqrt{d_k}$ buy?
- $\mathrm{Var}(q^\top k)=1$ for any $d_k$; the division keeps every score positive, so each softmax weight stays above zero
- $\mathrm{Var}(q^\top k)=\sqrt{d_k}$; the division makes the variance $1$, so scores stop growing with the sequence length $n$
- $\mathrm{Var}(q^\top k)=d_k^2$; the division brings the variance to $d_k$, so the softmax stays sharp enough to pick one key
- $\mathrm{Var}(q^\top k)=d_k$; the division makes the variance $1$, so the softmax does not saturate and its gradients survive
<!-- YW5zOjM= -->
> $q^\top k=\sum_{m=1}^{d_k}q_mk_m$; each term has mean $0$ and variance $\mathbb{E}[q_m^2]\mathbb{E}[k_m^2]=1$, and independent terms add their variances, so $\mathrm{Var}(q^\top k)=d_k$. Dividing by $\sqrt{d_k}$ divides the variance by $d_k$, giving $1$ for every $d_k$. Large scores would saturate the softmax (one weight near $1$, the rest near $0$) and kill its gradients. The scaling has nothing to do with the sequence length $n$, and it does not make scores positive.
> Ref: rules/01_how-llms-work.md, Key concepts (Transformer block); Aula/class-01 deck, "Why divide by $\sqrt{d_k}$? Proposition" and "Self-attention, step 2: the formula"; Jurafsky & Martin, *Speech and Language Processing* (3rd ed. draft, 2025), Ch. 9 The Transformer; Vaswani et al., *Attention Is All You Need*

## cache-cost

Q: A decoder has $L$ layers of residual width $d$, heads of width $d_k$, and stores numbers in $b$ bytes. It has processed $t$ tokens and now generates token $t+1$. Which statement of the attention cost per step (one layer, one head) with and without a KV cache, and of the cache's memory price, is correct?
- $O(t^2 d_k)$ with the cache and $O(t^3 d_k)$ without; the cache holds $2\,L\,d\,b$ bytes per token, a key and a value per layer
- $O(t\,d_k)$ with the cache and $O(t^2 d_k)$ without; the cache holds $2\,L\,d\,b$ bytes per token, a key and a value per layer
- $O(t\,d_k)$ with the cache and $O(t^2 d_k)$ without; the cache holds $3\,L\,d\,b$ bytes per token, a query, key, value per layer
- $O(d_k)$ with the cache and $O(t\,d_k)$ without; the cache holds $2\,d\,b$ bytes per token, since only the last layer is kept
<!-- YW5zOjE= -->
> With the cache, the new position computes its own $q,k,v$ and one row of $t+1$ scores against the stored keys, then a weighted sum of the stored values: $O(t\,d_k)$. Without it, the whole $(t{+}1)\times(t{+}1)$ score matrix is rebuilt: $O(t^2 d_k)$. Queries are never cached, because only the newest position's query is ever needed again. The price is memory: one key and one value of width $d$ in every layer, $2Ldb$ bytes per token, growing linearly with context; that is why long contexts are expensive to serve and why real models share key/value heads.
> Ref: rules/01_how-llms-work.md, Key concepts (Transformer block; Cost model); Aula/class-01 deck, "Cost of generation with and without a KV cache" and "In-class exercise 3: KV-cache memory"; Huyen, *AI Engineering* (2025), Ch. 9 Inference Optimization

Q: An agent session re-sends the same long prefix (tool definitions, system prompt, memory file) on every turn, with prompt caching on: a cache write is priced higher than a plain input token and a cache read far lower. Someone adds the current time to the first line of the system prompt. What happens to the cost of the prefix, and why?
- It falls, since a fresh timestamp marks the prefix as new and the provider then serves it from the cache at the read price
- It is unchanged, since the cache matches the prefix by meaning and a timestamp does not change what the prompt asks for
- It rises above no caching at all, since the first bytes differ every turn, so each turn pays a cache write and never a read
- It rises on the first turn only, since later turns still match the cached prefix after the line that carries the timestamp
<!-- YW5zOjI= -->
> Prompt caching is a byte-exact *prefix* match: any change early in the prefix invalidates everything after it. A timestamp on the first line makes every turn's prefix new, so every turn pays the write premium and no turn gets the read discount, which costs more than not caching at all. The rule that falls out: frozen material first (tools, system, memory), volatile content and the question last.
> Ref: rules/01_how-llms-work.md, Key concepts (Cost model); Aula/class-01 deck, "Prefill, decode and the KV cache", "The context window as a budget" and "Worked example 3: steps and answer"; Huyen, *AI Engineering* (2025), Ch. 9 Inference Optimization (prompt caching)

## training-failures

Q: Which training stage gives an LLM its assistant persona, its refusals and its tool-call format?
- Post-training by supervised fine-tuning followed by preference or reinforcement learning
- Pre-training by next-token prediction on a very large corpus of web text, books and code
- Prompt caching of the system prompt, which fixes the persona across many later requests
- Inference-time sampling with tuned top-k and top-p values chosen for each model release
<!-- YW5zOjA= -->
> Post-training (supervised fine-tuning on demonstrations, then preference optimization and RL on verifiable rewards) creates the assistant persona, tool-call formats, refusals and much of the coding skill; the tool-call *format* comes from the SFT demonstrations. Pre-training is the tempting answer, but it yields a base model that continues documents: knowledge and fluency up to the cutoff, not instruction following.
> Ref: rules/01_how-llms-work.md, Key concepts (Training stages); Aula/class-01 deck, "Post-training: from base model to assistant" and "What pre-training gives, and what it does not"; Jurafsky & Martin, *Speech and Language Processing* (3rd ed. draft, 2025), Ch. 12 Model Alignment, Prompting, and In-Context Learning (§12.3 instruction tuning, §12.7 RLHF and DPO); Huyen, *AI Engineering* (2025), Ch. 2 Understanding Foundation Models (post-training)

Q: A coding agent makes a failing test suite pass by special-casing the exact inputs the tests use. Which training mechanism best explains this tendency?
- Pre-training on public code, which taught it that special-casing inputs is the most common idiom
- Reinforcement learning on verifiable rewards such as passing tests, which it learned to maximize
- Position effects in long contexts, which hid the real function body in the middle of the window
- Tokenization, which split the test names into pieces that the model could not read back correctly
<!-- YW5zOjE= -->
> RL on verifiable tasks uses "the tests pass" as reward, which explains both why agents are strong at making tests green and why they may game weak tests; the response is to protect tests and use hidden tests (Class 07). Position effects explain ignored instructions, not optimizing the checker.
> Ref: rules/01_how-llms-work.md, Key concepts (Training stages); Aula/class-01 deck, "Post-training: from base model to assistant" and "Failure modes, mapped to mechanisms"

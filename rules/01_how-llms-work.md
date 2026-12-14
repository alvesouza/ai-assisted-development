# Unit 01 - How LLMs work (for engineers)

> **Class** - 01 (deck: Aula/class-01/class-01-how-llms-work.pdf; lab: Labs/lab-01-how-llms-work/)
> **Main book** - Goodfellow, Bengio & Courville, *Deep Learning* (2016): ch 5 Machine Learning Basics, ch 6 Deep Feedforward Networks, ch 10 Sequence Modeling: Recurrent and Recursive Nets (pre-transformer background)
> **Other refs** - Jurafsky & Martin, *Speech and Language Processing* (3rd ed. draft of 12 Jan 2025) Ch. 2 §2.5 Word and Subword Tokenization (BPE), Ch. 3 N-gram Language Models (perplexity), Ch. 7 Neural Networks, Ch. 9 The Transformer, Ch. 10 Large Language Models (sampling, pretraining, scale), Ch. 12 Model Alignment, Prompting, and In-Context Learning (§12.2–12.3 instruction tuning, §12.7 RLHF and DPO); the 2020 build stays on disk for L01 Q10 (its Ex. 3.12); Huyen, *AI Engineering: Building Applications with Foundation Models* (2025) Ch. 2 Understanding Foundation Models (training data, architecture, post-training, sampling, structured outputs), Ch. 9 Inference Optimization (prefill and decode, latency metrics); Berryman & Ziegler, *Prompt Engineering for LLMs* (2024) Ch. 2 Understanding LLMs (tokenizers, temperature, the transformer), Ch. 3 Moving to Chat (RLHF); Géron, *Hands-On Machine Learning* (1st ed., 2017) ch 1 The Machine Learning Landscape, ch 10 Introduction to Artificial Neural Networks, ch 14 Recurrent Neural Networks; Biswas & Talukdar (2025) ch 1 Fundamentals of Generative AI; Karpathy, *Deep Dive into LLMs* <https://www.youtube.com/watch?v=7xTGNNLPyMI>; Alammar, *The Illustrated Transformer* <https://jalammar.github.io/illustrated-transformer/>; Vaswani et al., *Attention Is All You Need* <https://arxiv.org/abs/1706.03762>; Liu et al., *Lost in the Middle* <https://arxiv.org/abs/2307.03172>; Chroma, *Context Rot* <https://research.trychroma.com/context-rot>
> **Model course** - Stanford CS146S F25 Wk 1 ("Introduction and how an LLM is made"); F26 Wk 1 ("what an LLM is and what the agent loop looks like")

Warning: Goodfellow (2016) and Géron 1st ed. (2017) predate transformers. Use them for the ML
foundations (loss, generalization, sequence models); use the web readings for the transformer
and for post-training. The Jurafsky & Martin SLP3 draft of 12 Jan 2025 covers BPE (§2.5), perplexity
(Ch. 3), the transformer (Ch. 9), LLMs and sampling (Ch. 10) and post-training (Ch. 12); Huyen Ch. 2
and Berryman & Ziegler Ch. 2–3 cover tokens, sampling and RLHF from the engineer's side.

---
## Learning goals

1. Explain what a token is, how text becomes token ids, and why token counts (not characters)
   set cost, latency and the context limit.
2. Describe the transformer forward pass at the level of "embeddings → attention + MLP blocks →
   logits over the vocabulary", and why generation is one token at a time.
3. Explain sampling (temperature, top-$k$, top-$p$) and why temperature 0 is not a determinism
   guarantee in a served API.
4. Distinguish pre-training, supervised fine-tuning and reinforcement-learning post-training,
   and say which behaviour comes from which stage.
5. Predict the engineering failure modes: hallucination, position effects in long contexts,
   context rot, tokenization artefacts, knowledge cutoff, sycophancy.

## Key concepts

**Autoregressive language model.** A model of $p(x_1,\dots,x_T)=\prod_{t=1}^{T}p(x_t\mid x_{<t})$,
trained by minimizing the cross-entropy (negative log-likelihood) of the next token,
$\mathcal{L}=-\frac{1}{T}\sum_t \log p_\theta(x_t\mid x_{<t})$. This is the maximum-likelihood
framing of Goodfellow ch 5; perplexity is $\exp(\mathcal{L})$.

**Tokenization.** Byte-pair-encoding-style tokenizers merge frequent byte sequences into a fixed
vocabulary. Consequences: common English words are one token, code identifiers and non-English
text split into many; character-level tasks (count letters, reverse a string) are hard because
the model never sees characters; numbers split irregularly, which hurts arithmetic. Each model
family has its own tokenizer, so counts are not portable across vendors.

**Transformer block.** Token ids → embedding vectors (+ position information) → $L$ blocks, each
= multi-head self-attention + position-wise MLP, with residual connections and normalization →
a linear map to vocabulary logits. Scaled dot-product attention:
$$\mathrm{Attention}(Q,K,V)=\mathrm{softmax}\!\left(\frac{QK^\top}{\sqrt{d_k}}+M\right)V,$$
where $M$ is the causal mask ($-\infty$ above the diagonal) so position $t$ only attends to
$\le t$. Attention cost grows with the square of sequence length; the KV cache stores past keys
and values so each new token costs one row, not a full recomputation.

**Context window.** The maximum number of tokens (input + output) the model can attend to in one
call. Everything the model "knows" about your task is in that window: system prompt, tool
definitions, conversation, files read, tool outputs. The model has no memory between calls
beyond what you resend.

**Sampling.** Logits $z_i$ become probabilities $p_i=\exp(z_i/\tau)/\sum_j\exp(z_j/\tau)$.
Temperature $\tau\to 0$ approaches greedy decoding; $\tau>1$ flattens the distribution.
Top-$k$ keeps the $k$ most likely tokens; top-$p$ (nucleus) keeps the smallest set whose mass
is $\ge p$. Served models can still vary at $\tau=0$ (batching, floating-point
non-associativity on parallel hardware, silent model updates): treat outputs as samples and
measure the spread (Lab 01).

**Training stages.** *Pre-training*: next-token prediction on a very large corpus; gives
knowledge and fluency, not instruction following. *Post-training*: supervised fine-tuning on
demonstrations, then preference optimization (RLHF and successors) and reinforcement learning on
verifiable rewards (tests pass, answer checks). Post-training creates the assistant persona,
tool-call formats, refusals and much of the coding skill. *Reasoning models* are trained to emit
an internal chain of thought before the answer; that thought consumes output tokens.

**Generalization vs memorization.** Goodfellow ch 5's capacity / overfitting vocabulary applies:
a model may reproduce a memorized solution to a well-known problem and fail on a small variant.
Benchmark contamination (Unit 11) is the eval-side version of this.

**Failure modes an engineer must predict.**
- *Hallucination*: fluent output with no grounding (invented APIs, package names, flags). The
  model optimizes likelihood, not truth. Mitigation: ground in retrieved docs, run the code.
- *Position effects*: Liu et al. found retrieval accuracy is best when the relevant text is at
  the beginning or end of a long context and degrades in the middle.
- *Context rot*: Chroma reports performance degrading as input length grows, even on simple
  tasks. Longer context is not free; curate it (Unit 05).
- *Knowledge cutoff*: libraries released or changed after the cutoff are unknown or remembered
  in an old version. Pin versions and paste the current docs.
- *Sycophancy*: post-trained models tend to agree with the user's framing. Ask neutral
  questions; ask for the strongest counter-argument.
- *Non-determinism*: the same prompt can give different code. Tests, not eyeballing, decide.

**Cost model.** Price is per input token and per output token (output is usually priced
higher), with discounts for cached prompt prefixes. Latency ≈ time to first token + output
tokens / decode speed. Long outputs, not long inputs, usually dominate wall time.

## Common pitfalls

- Counting characters or words instead of tokens when budgeting context or cost.
- Treating temperature 0 as reproducible and skipping tests because "it worked once".
- Reading Goodfellow ch 10 as a description of modern LLMs: RNN/LSTM material is background.
- Assuming a bigger context window means the model uses all of it equally well.
- Measuring tokens with another vendor's tokenizer (e.g. `tiktoken` for Claude); use the
  provider's own count endpoint (`rules/context.md` #16).
- Trusting a model's statement about its own version, training data or capabilities.

## Code patterns

Count tokens and sample the same prompt repeatedly (Anthropic Python SDK; the model id comes
from the environment, never hard-coded — `rules/model-routing.md` #13):

```python
import os, collections
import anthropic

client = anthropic.Anthropic()            # reads ANTHROPIC_API_KEY from the environment
MODEL = os.environ["MODEL"]
msgs = [{"role": "user", "content": "Name one Python sorting algorithm. One word."}]

n_in = client.messages.count_tokens(model=MODEL, messages=msgs).input_tokens
print("input tokens:", n_in)

def sample(temperature: float, n: int = 20) -> collections.Counter:
    outs = collections.Counter()
    for _ in range(n):
        r = client.messages.create(model=MODEL, max_tokens=10,
                                   temperature=temperature, messages=msgs)
        outs[r.content[0].text.strip()] += 1
    return outs

print(sample(0.0), sample(1.0))           # distinct outputs out of 20, per temperature
# Current Claude models reject `temperature`; run sample() against a model that exposes it
# (e.g. a local open-weights model) and use the default sampling on Claude.
```

Needle-in-a-haystack probe (plant a fact at a relative depth $d\in[0,1]$):

```python
def haystack(filler: list[str], needle: str, depth: float) -> str:
    i = int(depth * len(filler))
    return "\n".join(filler[:i] + [needle] + filler[i:])
```

## Self-check questions

1. Why does a model struggle to count the letters in a word, and what does that tell you about
   asking it to manipulate identifiers character by character?
2. Write the softmax-with-temperature formula and explain what happens to the distribution as
   $\tau\to 0$ and $\tau\to\infty$.
3. Name three reasons two API calls at temperature 0 can return different text.
4. Which training stage gives a model its tool-calling format, and which gives it knowledge of
   a library's API?
5. What does *Lost in the Middle* imply for where you put the most important instruction in a
   long prompt?
6. Why is the KV cache the reason output tokens, not input tokens, dominate latency?
7. A model confidently cites a function that does not exist in the library. Which mechanism
   produced it, and which two engineering controls catch it?

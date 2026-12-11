"""Reproduce and assert every number in the L01 (how LLMs work) answer key.
Run: python Listas/check/L01-check.py  (numpy only; deterministic)."""
import math
import numpy as np

def close(a, b, tol=5e-4):
    assert abs(a - b) <= tol, (a, b)

# Q3 (Geron ch10 Ex5): MLP 10 -> 50 -> 3, ReLU everywhere; shapes and a forward pass.
rng = np.random.default_rng(0)
m = 4
X = rng.normal(size=(m, 10)); Wh = rng.normal(size=(10, 50)); bh = rng.normal(size=50)
Wo = rng.normal(size=(50, 3)); bo = rng.normal(size=3)
relu = lambda a: np.maximum(a, 0)
Y = relu(relu(X @ Wh + bh) @ Wo + bo)
assert X.shape == (m, 10) and Wh.shape == (10, 50) and bh.shape == (50,)
assert Wo.shape == (50, 3) and bo.shape == (3,) and Y.shape == (m, 3)
Y_book = (X @ Wh + bh) @ Wo + bo            # Appendix A formula, no activations
assert not np.allclose(Y, Y_book)            # differs: the book's formula omits the ReLUs
assert (Y >= 0).all() and (Y_book < 0).any()
n_params = 10 * 50 + 50 + 50 * 3 + 3
assert n_params == 703
d, dff = 768, 3072                           # transformer MLP block, GPT-2 small sizes
mlp = d * dff + dff + dff * d + d
assert mlp == 4_722_432

# Q7: softmax with temperature, top-k, top-p. Tokens: return, yield, pass, raise.
z = np.array([2.0, 1.0, 0.5, -1.0])
def softmax(z, tau):
    e = np.exp((z - z.max()) / tau); return e / e.sum()
p1, p05, p2 = softmax(z, 1.0), softmax(z, 0.5), softmax(z, 2.0)
for got, exp in zip(p1, [0.6095, 0.2242, 0.1360, 0.0303]): close(got, exp)
for got, exp in zip(p05, [0.8420, 0.1140, 0.0419, 0.0021]): close(got, exp)
for got, exp in zip(p2, [0.4344, 0.2635, 0.2052, 0.0969]): close(got, exp)
topk = p1[:2] / p1[:2].sum()
close(topk[0], 0.7311); close(topk[1], 0.2689)
cum = np.cumsum(p1)                           # already sorted descending
close(cum[0], 0.6095); close(cum[1], 0.8337); close(cum[2], 0.9697)
k_nucleus = int(np.searchsorted(cum, 0.9) + 1)
assert k_nucleus == 3                         # {return, yield, pass}
nuc = p1[:3] / p1[:3].sum()
for got, exp in zip(nuc, [0.6285, 0.2312, 0.1402]): close(got, exp)
# tau -> 0: all mass on the argmax
assert softmax(z, 0.01)[0] > 0.999999

# Q8: causal scaled dot-product attention, 3 tokens, d_k = 2.
Q = np.array([[1., 0.], [0., 1.], [1., 1.]])
K = np.array([[1., 0.], [0., 1.], [1., 1.]])
V = np.array([[1., 0.], [0., 2.], [1., 1.]])
S = Q @ K.T / math.sqrt(2)
M = np.triu(np.full((3, 3), -np.inf), k=1)
A = np.exp(S + M - (S + M).max(axis=1, keepdims=True)); A /= A.sum(axis=1, keepdims=True)
O = A @ V
close(S[2, 0], 0.7071); close(S[2, 2], 1.4142)
close(A[1, 0], 0.3302); close(A[1, 1], 0.6698)
for got, exp in zip(A[2], [0.2483, 0.2483, 0.5035]): close(got, exp)
for got, exp in zip(O[1], [0.3302, 1.3395]): close(got, exp)
for got, exp in zip(O[2], [0.7517, 1.0000]): close(got, exp)
assert np.allclose(O[0], V[0])
# Without the mask, row 1 would see token 3: output changes (information from the future).
A_nm = np.exp(S - S.max(axis=1, keepdims=True)); A_nm /= A_nm.sum(axis=1, keepdims=True)
assert not np.allclose((A_nm @ V)[0], V[0])
for got, exp in zip((A_nm @ V)[0], [0.8022, 0.7967]): close(got, exp)

# Q9: cost and latency (hypothetical prices, USD per million tokens).
P_IN, P_OUT, P_CW, P_CR = 3.0, 15.0, 3.75, 0.30
cost = 40_000 * P_IN / 1e6 + 2_000 * P_OUT / 1e6
close(cost, 0.15, 1e-9)
lat = 0.8 + 2_000 / 50; close(lat, 40.8, 1e-9)
lat2 = 1.6 + 2_000 / 50; close(lat2, 41.6, 1e-9)
lat3 = 0.8 + 4_000 / 50; close(lat3, 80.8, 1e-9)
T, PREFIX = 30, 20_000
nocache = T * PREFIX * P_IN / 1e6; close(nocache, 1.80, 1e-9)
cached = PREFIX * P_CW / 1e6 + (T - 1) * PREFIX * P_CR / 1e6
close(cached, 0.249, 1e-9)
close(1 - cached / nocache, 0.8617, 1e-4)
broken = T * PREFIX * P_CW / 1e6; close(broken, 2.25, 1e-9)

# Q10: cross-entropy and perplexity.
pa = np.array([0.5, 0.25, 0.8, 0.1]); pb = np.array([0.6, 0.3, 0.7, 0.4])
La, Lb = -np.log(pa).mean(), -np.log(pb).mean()
close(La, 1.1513); close(math.exp(La), 3.1623)
close(Lb, 0.7469); close(math.exp(Lb), 2.1105)
close(-np.log(0.1), 2.3026)
print("L01: all assertions passed")

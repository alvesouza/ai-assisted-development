"""L11 check: reproduces and asserts every number in the L11 answer key.

Deterministic (bootstrap seed 0). Run: python Listas/check/L11-check.py
"""
import sys
from collections import Counter
from math import ceil, comb, isclose, sqrt
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent / "L11"))
from evals import judge_pair, paired_bootstrap, pass_at_k, pass_hat_k  # noqa: E402

T = 5e-4  # tolerance for numbers printed with 3-4 decimals

# ---- Q2 (AIMA 18.11): leave-one-out with a majority classifier on 100 + 100 examples ----------
labels = [1] * 100 + [0] * 100
hits = 0
for i, y in enumerate(labels):
    rest = labels[:i] + labels[i + 1:]
    pred = 1 if sum(rest) > len(rest) / 2 else 0
    hits += pred == y
assert hits == 0
# contrast: with 101 positive / 99 negative examples it always predicts 1 and scores 101/200
labels = [1] * 101 + [0] * 99
hits = sum((1 if sum(labels[:i] + labels[i + 1:]) > 99.5 else 0) == y for i, y in enumerate(labels))
assert hits == 101   # 100 or 101 positives remain among 199 in every fold


# ---- Q4 (AIMA 18.18): majority vote of K independent hypotheses with error eps --------------
def ensemble_error(K: int, eps: float, tie: float = 0.5) -> float:
    """P(majority wrong); a K/2-K/2 tie counts as an error with probability `tie`."""
    p = sum(comb(K, j) * eps**j * (1 - eps) ** (K - j) for j in range(K // 2 + 1, K + 1))
    if K % 2 == 0:
        p += tie * comb(K, K // 2) * eps ** (K // 2) * (1 - eps) ** (K // 2)
    return p


table = {(5, .1): .00856, (5, .2): .05792, (5, .4): .31744,
         (10, .1): .000891, (10, .2): .019581, (10, .4): .266568,
         (20, .1): .000004, (20, .2): .001579, (20, .4): .186092}
for (K, e), v in table.items():
    assert isclose(ensemble_error(K, e), v, abs_tol=1e-6), (K, e, ensemble_error(K, e))
# ties counted as errors (pessimistic) for the even K
assert isclose(ensemble_error(10, .4, tie=1), .366897, abs_tol=1e-6)
assert isclose(ensemble_error(20, .4, tie=1), .244663, abs_tol=1e-6)
# correlated counterexample: K=3, regions A,B,C of 20% each, D of 40%
regions = {"A": .2, "B": .2, "C": .2, "D": .4}
wrong = {1: {"A", "B"}, 2: {"B", "C"}, 3: {"A", "C"}}
for h in wrong:
    assert isclose(sum(regions[r] for r in wrong[h]), .4)
maj_wrong = sum(w for r, w in regions.items() if sum(r in wrong[h] for h in wrong) >= 2)
assert isclose(maj_wrong, .6)
assert isclose(min(1, 3 * .4 / 2), .6)          # upper bound K*eps/ceil((K+1)/2)

# ---- Q5: pass@k and pass^k --------------------------------------------------------------------
tasks = [(10, 3), (10, 0), (10, 9)]
assert isclose(pass_at_k(10, 3, 3), 1 - 35 / 120) and isclose(1 - 35 / 120, .708333, abs_tol=1e-6)
assert isclose(1 - .7**3, .657)
assert isclose(pass_hat_k(10, 3, 3), 1 / 120) and isclose(.3**3, .027)
assert isclose(pass_hat_k(10, 9, 3), comb(9, 3) / comb(10, 3)) and isclose(comb(9, 3) / 120, .7)
m = lambda xs: sum(xs) / len(xs)
assert isclose(m([pass_at_k(n, c, 1) for n, c in tasks]), .4)
assert isclose(m([pass_at_k(n, c, 3) for n, c in tasks]), .569444, abs_tol=1e-6)
assert isclose(m([1 - (1 - c / n) ** 3 for n, c in tasks]), .552)
assert isclose(m([pass_hat_k(n, c, 3) for n, c in tasks]), .236111, abs_tol=1e-6)
assert isclose(m([(c / n) ** 3 for n, c in tasks]), .252)
assert pass_at_k(10, 9, 3) == 1.0                # n - c = 1 < k

# ---- Q6: error bars on a 50-task suite ----------------------------------------------------------
p, n = 31 / 50, 50
se = sqrt(p * (1 - p) / n)
assert isclose(p, .62) and isclose(se, .068644, abs_tol=1e-6)
assert isclose(p - 1.96 * se, .4855, abs_tol=T) and isclose(p + 1.96 * se, .7545, abs_tol=T)
n_req = 1.96**2 * p * (1 - p) / .05**2
assert isclose(n_req, 362.03, abs_tol=.01) and ceil(n_req) == 363
assert ceil(1.96**2 * .25 / .05**2) == 385        # worst case p = 0.5
# B solves 27/50 on the same tasks; unpaired difference
pb = 27 / 50
se_d = sqrt(p * (1 - p) / n + pb * (1 - pb) / n)
assert isclose(p - pb, .08) and isclose(se_d, .09839, abs_tol=1e-5)
assert isclose(p - pb - 1.96 * se_d, -.1128, abs_tol=T) and isclose(p - pb + 1.96 * se_d, .2728, abs_tol=T)
# 50 -> 200 tasks halves the SE
assert isclose(sqrt(p * (1 - p) / 200), se / 2)

# ---- Q7: paired versus unpaired comparison ------------------------------------------------------
A = [1.0, .8, .2, .6, 1.0, .4, 0.0, .8, .6, 1.0, .2, .4]
B = [.8, .6, 0.0, .6, .8, .2, 0.0, .6, .4, 1.0, .2, .2]
a, b = np.array(A), np.array(B)
d = a - b
assert isclose(a.mean(), .583333, abs_tol=1e-6) and isclose(b.mean(), .45)
assert isclose(d.mean(), .133333, abs_tol=1e-6)
se_un = sqrt(a.var(ddof=1) / 12 + b.var(ddof=1) / 12)
se_pa = d.std(ddof=1) / sqrt(12)
assert isclose(a.std(ddof=1), .3460, abs_tol=T) and isclose(b.std(ddof=1), .3317, abs_tol=T)
assert isclose(d.std(ddof=1), .0985, abs_tol=T)
assert isclose(se_un, .1384, abs_tol=T) and isclose(se_pa, .0284, abs_tol=T)
assert isclose(d.mean() - 1.96 * se_un, -.1378, abs_tol=T) and isclose(d.mean() + 1.96 * se_un, .4045, abs_tol=T)
assert isclose(d.mean() - 1.96 * se_pa, .0776, abs_tol=T) and isclose(d.mean() + 1.96 * se_pa, .1890, abs_tol=T)
assert isclose(np.corrcoef(a, b)[0, 1], .9586, abs_tol=T)
# identity: Var(d) = Var(a) + Var(b) - 2 Cov(a, b)
assert isclose(d.var(ddof=1), a.var(ddof=1) + b.var(ddof=1) - 2 * np.cov(a, b)[0, 1])
mean, (lo, hi) = paired_bootstrap(A, B, reps=10_000, seed=0)
assert isclose(mean, .133333, abs_tol=1e-6)
assert isclose(lo, .083333, abs_tol=1e-6) and isclose(hi, .183333, abs_tol=1e-6)
assert sum(x > 0 for x in d) == 8 and sum(x < 0 for x in d) == 0

# ---- Q8: position-swapped LLM judge --------------------------------------------------------------
# (verdict with x in slot a, verdict with y in slot a): count
cells = {("a", "b"): 14, ("b", "a"): 8, ("a", "a"): 12, ("b", "b"): 2,
         ("a", "tie"): 2, ("tie", "tie"): 2}
assert sum(cells.values()) == 40
final = Counter()
for (v1, v2), k in cells.items():
    final[judge_pair(v1, v2)] += k
assert final == Counter({"x": 14, "y": 8, "tie": 18})
consistent = sum(k for (v1, v2), k in cells.items()
                 if {"a": "x", "b": "y", "tie": "tie"}[v1] == {"a": "y", "b": "x", "tie": "tie"}[v2])
assert consistent == 24 and isclose(consistent / 40, .6)
slot_a = sum(k * ((v1 == "a") + (v2 == "a")) for (v1, v2), k in cells.items())
slot_b = sum(k * ((v1 == "b") + (v2 == "b")) for (v1, v2), k in cells.items())
ties = 80 - slot_a - slot_b
assert (slot_a, slot_b, ties) == (48, 26, 6)
assert isclose(slot_a / (slot_a + slot_b), .6486, abs_tol=T)
naive_x = sum(k for (v1, _), k in cells.items() if v1 == "a")      # one order only, x in slot a
assert naive_x == 28 and isclose(naive_x / 40, .7)
assert isclose(final["x"] / (final["x"] + final["y"]), .6364, abs_tol=T)
assert isclose((final["x"] - final["y"]) / 40, .15)

print("L11-check: all assertions passed")

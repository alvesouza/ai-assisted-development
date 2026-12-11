"""Reproduce every number in lista-L12-llm-apps (answer key). Run: python Listas/check/L12-check.py"""
import math
import runpy
from pathlib import Path

TOL = 5e-7


def close(a, b, tol=TOL):
    assert abs(a - b) <= tol, (a, b)


# ---------------------------------------------------------------- Q8: RRF and recall@k
def rrf(*rankings, k=60):
    score = {}
    for ranking in rankings:
        for rank, doc in enumerate(ranking, start=1):
            score[doc] = score.get(doc, 0.0) + 1.0 / (k + rank)
    return score


lexical = ["d3", "d7", "d1", "d9", "d2"]
dense = ["d1", "d3", "d5", "d2", "d8"]
s = rrf(lexical, dense)
fused = sorted(s, key=s.get, reverse=True)
for d in fused:
    print(f"Q8 RRF {d}: {s[d]:.7f}")
assert fused == ["d3", "d1", "d2", "d7", "d5", "d9", "d8"]
close(s["d3"], 1 / 61 + 1 / 62); close(s["d3"], 0.0325225)
close(s["d1"], 0.0322665); close(s["d2"], 0.0310096)
close(s["d7"], 0.0161290); close(s["d5"], 0.0158730)
close(s["d9"], 0.0156250); close(s["d8"], 0.0153846)
assert len(set(round(v, 12) for v in s.values())) == len(s)  # no ties
gold = "d7"
for name, r in (("lexical", lexical), ("dense", dense), ("fused", fused)):
    print(f"Q8 {name}: hit@3={gold in r[:3]}, hit@5={gold in r[:5]}")
assert gold in lexical[:3] and gold not in dense[:5] and gold not in fused[:3] and gold in fused[:5]

gold_rank = {"q1": 1, "q2": 2, "q3": 4, "q4": None, "q5": 3}   # None = not in the top 5
def recall_at(k):
    return sum(r is not None and r <= k for r in gold_rank.values()) / len(gold_rank)
print("Q8 recall@1,3,5:", recall_at(1), recall_at(3), recall_at(5))
assert (recall_at(1), recall_at(3), recall_at(5)) == (0.2, 0.6, 0.8)

# ---------------------------------------------------------------- Q9: cosine vs dot product
def dot(u, v): return sum(a * b for a, b in zip(u, v))
def cos(u, v): return dot(u, v) / math.sqrt(dot(u, u) * dot(v, v))

q = (1, 2, 2); docs = {"d1": (2, 1, 2), "d2": (0, 3, 4), "d3": (4, 0, 3)}
c = {d: cos(q, v) for d, v in docs.items()}
p = {d: dot(q, v) for d, v in docs.items()}
print("Q9 cos:", c, "dot:", p)
close(c["d1"], 8 / 9); close(c["d2"], 14 / 15); close(c["d3"], 2 / 3)
assert sorted(c, key=c.get, reverse=True) == ["d2", "d1", "d3"]
assert p == {"d1": 8, "d2": 14, "d3": 10} and sorted(p, key=p.get, reverse=True) == ["d2", "d3", "d1"]
P = lambda x: (x[2], x[0], x[1])           # stylised "model B": same geometry, other coordinates
cb = {d: cos(q, P(v)) for d, v in docs.items()}
print("Q9 mixed (q from A, docs from B):", cb)
close(cb["d1"], 8 / 9); close(cb["d2"], 2 / 3); close(cb["d3"], 11 / 15)
assert sorted(cb, key=cb.get, reverse=True) == ["d1", "d3", "d2"]
for d, v in docs.items():
    close(cos(P(q), P(v)), c[d])           # both in B: cosines preserved

# ---------------------------------------------------------------- Q10: structured output
runpy.run_path(str(Path(__file__).with_name("L12") / "structured_output.py"), run_name="__main__")

# ---------------------------------------------------------------- Q11: prompt caching cost
price = 3.0 / 1e6           # USD per input token (illustrative)
Pf, V, N = 20_000, 500, 1_000
write, read = 1.25, 0.10
no_cache = N * (Pf + V) * price
good = ((write * Pf + V) + (N - 1) * (read * Pf + V)) * price
bad = N * (write * Pf + V) * price
saving = 1 - good / no_cache
h = (write - 1) / (write - read)          # break-even hit rate
print(f"Q11 no cache {no_cache:.4f}, good order {good:.4f}, bad order {bad:.4f}, saving {saving:.6f}, break-even h {h:.6f}")
close(no_cache, 61.5); close(good, 7.569); close(bad, 76.5)
close(saving, 0.876927, 1e-6); close(h, 0.217391, 1e-6)
# per-request cost at h equals the uncached cost
close(h * (read * Pf + V) + (1 - h) * (write * Pf + V), Pf + V, 1e-9)

print("L12-check: all assertions passed")

"""Reproduce every number in the L08 answer key (lista-L08-ai-code-review). Run: python Listas/check/L08-check.py"""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).parent / "L08"))
from fitness import metrics, fitness, DEPS, ABSTRACT, TOTAL   # noqa: E402

close = lambda a, b, t=1e-4: abs(a - b) < t

# Q7: modularity metrics
m = metrics(DEPS, ABSTRACT, TOTAL)
exp = {"Api": (0, 3, 1.0, 0.0, 0.0), "Orders": (2, 2, 0.5, 0.125, 0.375),
       "Billing": (1, 3, 0.75, 1 / 6, 0.0833), "Contracts": (3, 0, 0.0, 0.8, 0.2),
       "Shared": (2, 0, 0.0, 0.0, 1.0)}
for k, v in exp.items():
    assert m[k][:2] == v[:2] and all(close(x, y) for x, y in zip(m[k][2:], v[2:])), (k, m[k])
assert fitness(DEPS, ABSTRACT, TOTAL) == ["Shared"]
# before the agent's Billing -> Orders edge
before = {**DEPS, "Billing": {"Contracts", "Shared"}}
mb = metrics(before, ABSTRACT, TOTAL)
assert close(mb["Orders"][2], 2 / 3) and close(mb["Orders"][4], 0.2083)
assert close(mb["Billing"][2], 2 / 3) and close(mb["Billing"][4], 0.1667)
# I for the unit's self-check: Ca=6, Ce=2
assert close(2 / (6 + 2), 0.25)

# Q8: reviewer scoring
planted, high = 8, 3
A = "TTTFTTFTFFTFFF"            # run A findings sorted by confidence, T = matches a planted defect
assert len(A) == 14 and A.count("T") == 7
rA, pA = 7 / planted, 7 / 14
fA = 2 * pA * rA / (pA + rA)
rB, pB = 3 / planted, 3 / 4
fB = 2 * pB * rB / (pB + rB)
assert close(rA, 0.875) and close(pA, 0.5) and close(fA, 0.6364)
assert close(rB, 0.375) and close(pB, 0.75) and close(fB, 0.5)
top6 = A[:6].count("T")
assert top6 == 5 and close(top6 / 6, 0.8333) and close(top6 / planted, 0.625)
assert close(2 * (5/6) * (5/8) / (5/6 + 5/8), 0.7143)
# run B found all 3 high-severity defects: recall on high = 1, on the other 5 = 0
assert close(3 / high, 1.0) and close(0 / (planted - high), 0.0)
print("L08: all numbers reproduced")

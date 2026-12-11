"""Reproduce every number in the L09 answer key (lista-L09-legacy-refactoring). Run: python Listas/check/L09-check.py
The programs are checked separately: L09/refactor_rates.py (python), L09/string_tail.c (gcc),
L09/LegacyTests (dotnet test)."""
from math import ceil, log2

close = lambda a, b, t=1e-4: abs(a - b) < t

# Q9: SWE-bench-style grading
before = {"t1": 1, "t2": 1, "t3": 1, "t4": 1, "t5": 0, "t6": 0}
gold   = {"t1": 1, "t2": 1, "t3": 1, "t4": 1, "t5": 1, "t6": 1}
f2p = sorted(t for t in before if not before[t] and gold[t])
p2p = sorted(t for t in before if before[t] and gold[t])
assert f2p == ["t5", "t6"] and p2p == ["t1", "t2", "t3", "t4"]
cands = {"P1": {**gold, "t6": 0}, "P2": {**gold, "t3": 0}, "P3": dict(gold)}
resolved = {k: all(v[t] for t in f2p + p2p) for k, v in cands.items()}
assert resolved == {"P1": False, "P2": False, "P3": True}
assert close(13 / 40, 0.325)

# Q10: bisect
assert ceil(log2(300)) == 9                      # worst-case test runs to find the first bad commit
p_ok_single = 0.9 ** 9                           # 9 good commits tested once, none flakes
assert close(p_ok_single, 0.3874) and close(1 - p_ok_single, 0.6126)
p_false_bad_3 = 0.1 ** 3                         # "bad" only if all 3 runs fail
assert close(1 - (1 - p_false_bad_3) ** 9, 0.008964)
assert 9 * 3 == 27                               # worst-case test runs with triple runs
print("L09: all numbers reproduced")

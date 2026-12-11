"""Reproduce every number in lista-L13-delivery-impact (answer key). Run: python Listas/check/L13-check.py"""
import subprocess
import sys
from itertools import permutations
from pathlib import Path

HERE = Path(__file__).parent


def close(a, b, tol=5e-5):
    assert abs(a - b) <= tol, (a, b)


# ---------------------------------------------------------------- Q1: commit stage timing
commit = {"compile": 1.5, "unit": 3.0, "lint": 0.5, "sast": 1.0, "secrets": 0.3, "sca": 0.7}
seq = sum(commit.values())
crit = max(commit["compile"] + commit["unit"], commit["lint"], commit["sast"], commit["secrets"], commit["sca"])
print(f"Q1 sequential {seq} min, critical path {crit} min")
close(seq, 7.0); close(crit, 4.5)

# ---------------------------------------------------------------- Q2: gate order
gates = {"G1": (1, 0.20), "G2": (8, 0.25), "G3": (3, 0.05), "G4": (20, 0.10), "G5": (30, 0.15)}  # cost, reject prob


def expected_cost(order):
    total, reach = 0.0, 1.0
    for g in order:
        c, r = gates[g]
        total += reach * c
        reach *= 1 - r
    return total


naive = ["G5", "G4", "G2", "G3", "G1"]
ratio = {g: c / r for g, (c, r) in gates.items()}
machine = sorted(["G1", "G2", "G3", "G4"], key=ratio.get)
best = machine + ["G5"]
brute = min((list(p) + ["G5"] for p in permutations(["G1", "G2", "G3", "G4"])), key=expected_cost)
print("Q2 ratios", ratio, "best", best, "naive", round(expected_cost(naive), 4), "best", round(expected_cost(best), 4))
assert best == ["G1", "G2", "G3", "G4", "G5"] and brute == best
close(expected_cost(naive), 55.3863); close(expected_cost(best), 35.99)
reach_human = 0.8 * 0.75 * 0.95 * 0.9
close(reach_human, 0.513); close(reach_human * 30, 15.39)

# ---------------------------------------------------------------- Q3: DORA metrics (program)
subprocess.run([sys.executable, str(HERE / "L13" / "dora.py")], check=True)

# ---------------------------------------------------------------- Q4: error budget
minutes = 30 * 24 * 60
budget = (1 - 0.999) * minutes
left = budget - 12 - 25
print(f"Q4 budget {budget:.1f} min, left {left:.1f} min = {left / budget:.4f}")
close(budget, 43.2); close(left, 6.2); close(left / budget, 0.143519)
req, slo = 50_000_000, 0.9995
allowed = (1 - slo) * req
per_hour = req / (30 * 24)
canary = 0.05 * per_hour * 2 * 0.02
full = per_hour * 2 * 0.02
print(f"Q4 allowed {allowed:.0f}, per hour {per_hour:.1f}, canary {canary:.1f} ({canary / allowed:.4%}), full {full:.1f} ({full / allowed:.4%})")
close(allowed, 25_000, 1e-6); close(per_hour, 69444.4, 0.05)
close(canary, 138.9, 0.05); close(full, 2777.8, 0.05)
close(canary / allowed, 0.005556); close(full / allowed, 0.111111)

# ---------------------------------------------------------------- Q5: protected paths (program; exit 1 = flagged)
r = subprocess.run([sys.executable, str(HERE / "L13" / "protected_paths.py")])
assert r.returncode == 1

# ---------------------------------------------------------------- Q7: Simpson's paradox
data = {("agent", "small"): (40, 4), ("agent", "large"): (10, 4),
        ("human", "small"): (20, 1), ("human", "large"): (40, 12)}   # (deploys, failed)
cfr = {k: f / n for k, (n, f) in data.items()}
overall = {o: sum(data[o, s][1] for s in ("small", "large")) / sum(data[o, s][0] for s in ("small", "large"))
           for o in ("agent", "human")}
w = {s: (data["agent", s][0] + data["human", s][0]) / 110 for s in ("small", "large")}
std = {o: sum(w[s] * cfr[o, s] for s in w) for o in ("agent", "human")}
print("Q7 strata", cfr, "overall", overall, "standardized", std)
close(cfr["agent", "small"], 0.10); close(cfr["human", "small"], 0.05)
close(cfr["agent", "large"], 0.40); close(cfr["human", "large"], 0.30)
close(overall["agent"], 0.16); close(overall["human"], 13 / 60); close(overall["human"], 0.216667)
close(std["agent"], 26 / 110); close(std["agent"], 0.236364); close(std["human"], 18 / 110); close(std["human"], 0.163636)
assert overall["agent"] < overall["human"] and all(cfr["agent", s] > cfr["human", s] for s in ("small", "large"))

print("L13-check: all assertions passed")

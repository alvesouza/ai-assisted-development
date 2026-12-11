"""Reproduce every number in the L06 (agentic workflows) answer key and run Listas/check/L06/*.py.
Run: python Listas/check/L06-check.py  (stdlib only; deterministic)."""
import pathlib, subprocess, sys

def close(a, b, tol=1e-9):
    assert abs(a - b) <= tol, (a, b)

# Q11 (a): Lab 06 comparison, hypothetical prices in USD per million tokens.
P_IN, P_OUT, P_MIN = 3.0, 15.0, 1.0           # input, output, human review USD per minute
runs = {  # workflow: (runs, accepted PRs, input MTok, output MTok, review minutes)
    "single": (5, 3, 2.0, 0.10, 75),
    "plan-then-execute": (5, 4, 2.6, 0.12, 50),
    "planner+implementer+reviewer": (5, 4, 6.0, 0.25, 40),
}
expect = {  # token cost, token cost per accepted PR, review min per accepted PR, total per accepted PR
    "single": (7.5, 2.5, 25.0, 27.5),
    "plan-then-execute": (9.6, 2.4, 12.5, 14.9),
    "planner+implementer+reviewer": (21.75, 5.4375, 10.0, 15.4375),
}
for w, (n, acc, tin, tout, rev) in runs.items():
    tok = tin * P_IN + tout * P_OUT
    got = (tok, tok / acc, rev / acc, tok / acc + P_MIN * rev / acc)
    for g, e in zip(got, expect[w]):
        close(g, e)
best = min(expect, key=lambda w: expect[w][3])
assert best == "plan-then-execute"
close(3 / 5, 0.6); close(4 / 5, 0.8)            # acceptance rates

# Q11 (b): parallel agents with merge overhead (minutes).
CONTRACTS, MERGE, CONFLICT = 20, 10, 25
items = [60, 45, 45, 30]
seq = CONTRACTS + sum(items) + MERGE            # one agent, one final merge
par = CONTRACTS + max(items) + MERGE * len(items)
assert (seq, par) == (210, 120); close(seq / par, 1.75)
par_conf = par + 2 * CONFLICT                   # two of the four merges conflict
assert par_conf == 170; close(seq / par_conf, 210 / 170); assert round(seq / par_conf, 3) == 1.235
items8 = [22.5] * 8                             # same 180 minutes split over 8 agents
par8 = CONTRACTS + max(items8) + MERGE * len(items8)
close(par8, 122.5); assert round(seq / par8, 3) == 1.714
# break-even: parallel beats sequential while 20 + 180/k + 10k < 210 (equal items)
ks = [k for k in range(1, 20) if CONTRACTS + 180 / k + MERGE * k < seq]
assert ks == list(range(2, 18)) and min(range(1, 20), key=lambda k: CONTRACTS + 180 / k + MERGE * k) == 4

here = pathlib.Path(__file__).parent / "L06"
for prog in sorted(here.glob("*.py")):
    r = subprocess.run([sys.executable, str(prog)], capture_output=True, text=True, cwd=here)
    print(r.stdout.strip().splitlines()[-1])
    assert r.returncode == 0, r.stderr
print("L06: all assertions passed")

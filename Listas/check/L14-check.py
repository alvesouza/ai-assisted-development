"""Reproduce every number in the L14 answer key (lista-L14-architecture-capstone). Run: python Listas/check/L14-check.py"""
import pathlib, subprocess, sys
from math import sqrt
sys.path.insert(0, str(pathlib.Path(__file__).parent / "L14"))
from route import route, RESULTS, VOLUME            # noqa: E402
from gateway_fitness import violations, SAMPLE      # noqa: E402

close = lambda a, b, t=1e-4: abs(a - b) < t

# Q9 routing
assert {k: route(k, r) for k, r in RESULTS.items()} == {"small-fix": "M-medium", "refactor": "L-high"}
assert {k: route(k, r, 0.95) for k, r in RESULTS.items()} == {"small-fix": "L-high", "refactor": "escalate-to-human"}
routed = 400 * 0.21 + 60 * 2.40
all_l = 400 * 0.90 + 60 * 2.40
assert close(routed, 228.0) and close(all_l, 504.0) and close(all_l - routed, 276.0)
assert close((all_l - routed) / all_l, 0.547619)
assert close(0.04 / 0.86, 0.046512) and close(0.21 / 0.94, 0.223404)
se = sqrt(0.94 * 0.06 / 50)
assert close(se, 0.033586) and close(0.94 - 1.96 * se, 0.874171)

# Q10 compliance fitness function
assert violations(SAMPLE) == ["search/rerank.py:2 openai", "billing/notes.py:1 anthropic.types"]
r = subprocess.run([sys.executable, str(pathlib.Path(__file__).parent / "L14" / "gateway_fitness.py")],
                   capture_output=True, text=True)
assert r.returncode == 1, r
print("L14: all numbers reproduced")

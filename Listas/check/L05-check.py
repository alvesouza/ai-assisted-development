"""Reproduce every number in the L05 (context engineering) answer key and run the L05 programs.
Run: python Listas/check/L05-check.py  (stdlib only)."""
import pathlib, subprocess, sys

def close(a, b, tol=1e-9): assert abs(a - b) <= tol, (a, b)

# Q4 (PP section 42 Challenge): is automating a manual release checklist worth it?
HEAD = 100_000                       # US$ per head per year, the book's footnote 5
HOURS = 48 * 40                      # working hours per year assumed
rate = HEAD / HOURS; close(rate, 52.0833, 1e-4)
manual_h = 25 / 60 * 3 * 48          # 25 min, 3 times a week, 48 weeks
close(manual_h, 60.0)
close(manual_h * rate, 3125.0, 1e-6)
build = 16 * rate; close(build, 833.333, 1e-3)
weekly = 25 / 60 * 3 * rate; close(weekly, 65.1042, 1e-4)
close(build / weekly, 12.8, 1e-9)    # payback in weeks
# Same question with an agent doing the manual steps: 3 runs/week, USD 0.40 each, 10 min human review.
agent_year = 48 * 3 * (0.40 + 10 / 60 * rate); close(agent_year, 1307.6, 1e-6)

# Q7: standing cost x turns.
assert 1_200 * 40 == 48_000
assert 3_000 * 50 == 150_000         # the repo's own example (tools/token_report.py docstring)
P_IN, P_CW, P_CR = 3.0, 3.75, 0.30   # hypothetical USD per million tokens
close(48_000 * P_IN / 1e6, 0.144)
close(1_200 * P_CW / 1e6 + 39 * 1_200 * P_CR / 1e6, 0.01854)
close(1 - 0.01854 / 0.144, 0.87125, 1e-5)
# skills: descriptions always loaded vs bodies on demand
assert 30 * 60 == 1_800 and 30 * 1_500 == 45_000
assert 1_800 * 40 == 72_000 and 1_800 * 40 + 2 * 1_500 * 20 == 132_000   # two skills used from turn 21
close(45_000 / 200_000, 0.225)

here = pathlib.Path(__file__).parent / "L05"
for prog, args in (("address_book.py", []), ("guard_paths.py", ["--selftest"])):
    r = subprocess.run([sys.executable, str(here / prog), *args], capture_output=True, text=True, cwd=here)
    assert r.returncode == 0, r.stderr
    print(r.stdout.strip().splitlines()[-1])
print("L05: all assertions passed")

"""L07 Question 8: a hand-rolled mutation run on clamp() (what mutmut / Stryker.NET automate).
Each mutant is one textual change to SOURCE; a suite kills a mutant if any of its checks fails.
Run: python mutation.py"""

SOURCE = "def clamp(x, lo, hi):\n    return lo if x < lo else (hi if x > hi else x)\n"

MUTANTS = {                     # id: (original fragment, replacement)
    "M1": ("x < lo", "x <= lo"),
    "M2": ("x > hi", "x >= hi"),
    "M3": ("x < lo", "x > lo"),
    "M4": ("return lo if", "return hi if"),
    "M5": ("x > hi", "x < hi"),
    "M6": ("else x)", "else lo)"),
    "M7": ("x < lo", "x < hi"),
}
EQUIVALENT = {"M1", "M2"}       # at x == lo (x == hi) both branches return the same value

# All three suites execute all three branches (100% line and branch coverage).
NO_ASSERT = [lambda f: f(5, 0, 10) is not None,
             lambda f: f(-1, 0, 10) is not None,
             lambda f: f(11, 0, 10) is not None]
WEAK = [lambda f: f(5, 0, 10) == 5,
        lambda f: f(-1, 0, 10) is not None,           # runs the lo branch, checks nothing about it
        lambda f: f(11, 0, 10) == 10]
STRONG = WEAK + [lambda f: f(-1, 0, 10) == 0,
                 lambda f: f(11, 0, 10) == 10,
                 lambda f: f(0, 0, 10) == 0,
                 lambda f: f(10, 0, 10) == 10]


def build(src: str):
    ns: dict = {}
    exec(src, ns)
    return ns["clamp"]


def run(suite) -> tuple[set, set]:
    """Return (killed, survived) mutant ids for the suite; the original must pass it."""
    assert all(check(build(SOURCE)) for check in suite)
    killed = set()
    for mid, (old, new) in MUTANTS.items():
        assert SOURCE.count(old) == 1, mid
        f = build(SOURCE.replace(old, new))
        if not all(check(f) for check in suite):
            killed.add(mid)
    return killed, set(MUTANTS) - killed


def score(killed: set) -> float:
    return len(killed) / (len(MUTANTS) - len(EQUIVALENT))


if __name__ == "__main__":
    for name, suite in (("no-assert", NO_ASSERT), ("weak", WEAK), ("strong", STRONG)):
        k, s = run(suite)
        print(f"{name}: killed {sorted(k)} survived {sorted(s)} score {len(k)}/{len(MUTANTS) - len(EQUIVALENT)}"
              f" = {score(k):.2f}")
    kn, _ = run(NO_ASSERT)
    assert kn == set() and score(kn) == 0.0
    kw, sw = run(WEAK)
    assert sw - EQUIVALENT == {"M4"} and score(kw) == 0.8
    ks, ss = run(STRONG)
    assert ss == EQUIVALENT and score(ks) == 1.0
    print("mutation: all assertions passed")

"""AIMA 3rd ed. Exercise 11.7: programs as plans. Simulates the Assign/Allocate action schemas,
shows two slips in the Instructor's Manual answer: its last step Assign(R2, R1) misses the goal (Assign(R2, R3)
works), and its Allocate gives the new register no Value, so Assign(R3, R1) is not applicable as printed;
and searches for the shortest plans with and without a third register. Run: python swap_plan.py"""
from collections import deque
from itertools import permutations

INIT = frozenset({("Register", "R1"), ("Register", "R2"), ("Value", "R1", "V1"), ("Value", "R2", "V2")})
GOAL = {("Value", "R1", "V2"), ("Value", "R2", "V1")}


def value(s, r):
    return next((f[2] for f in s if f[0] == "Value" and f[1] == r), None)


def assign(s, dr, sr):
    """Action(Assign(dr, sr), PRECOND: Register(dr) & Register(sr) & Value(dr, dv) & Value(sr, sv),
    EFFECT: Value(dr, sv) & ~Value(dr, dv)). Returns None if not applicable."""
    dv, sv = value(s, dr), value(s, sr)
    if ("Register", dr) not in s or ("Register", sr) not in s or dv is None or sv is None:
        return None
    return (s - {("Value", dr, dv)}) | {("Value", dr, sv)}


def allocate(s, r, literal=False):
    """Action(Allocate(r), EFFECT: Register(r)) as printed in the IM (literal=True), or the repaired
    schema whose effect also gives the new register a placeholder value: Register(r) & Value(r, Null)."""
    return s | {("Register", r)} if literal else s | {("Register", r), ("Value", r, "Null")}


def run(plan, literal=False):
    """Apply the plan; returns the final state, or the first inapplicable step as ("FAIL", step)."""
    s = INIT
    for step in plan:
        t = allocate(s, step[1], literal) if step[0] == "Allocate" else assign(s, step[1], step[2])
        if t is None:
            return ("FAIL", step)
        s = t
    return s


def shortest(start, regs):
    """BFS over Assign actions among the given registers (Allocate already applied)."""
    q, seen = deque([(start, [])]), {start}
    while q:
        s, plan = q.popleft()
        if GOAL <= s:
            return plan
        for dr, sr in permutations(regs, 2):
            t = assign(s, dr, sr)
            if t is not None and t not in seen:
                seen.add(t); q.append((t, plan + [("Assign", dr, sr)]))
    return None


if __name__ == "__main__":
    im = [("Allocate", "R3"), ("Assign", "R3", "R1"), ("Assign", "R1", "R2"), ("Assign", "R2", "R1")]
    fixed = im[:3] + [("Assign", "R2", "R3")]
    lit = run(fixed, literal=True)
    print("IM schemas taken literally:", lit)
    assert lit == ("FAIL", ("Assign", "R3", "R1"))            # Value(R3, dv) precondition never holds
    s_im, s_fix = run(im), run(fixed)
    print("IM plan ends with", {r: value(s_im, r) for r in ("R1", "R2", "R3")})
    print("fixed plan ends with", {r: value(s_fix, r) for r in ("R1", "R2", "R3")})
    assert not GOAL <= s_im and value(s_im, "R2") == "V2"      # IM plan: both registers hold V2
    assert GOAL <= s_fix
    assert shortest(INIT, ["R1", "R2"]) is None                  # no swap without a third register
    p = shortest(allocate(INIT, "R3"), ["R1", "R2", "R3"])
    print("shortest after Allocate(R3):", p)
    assert len(p) == 3
    print("swap_plan: all assertions passed")

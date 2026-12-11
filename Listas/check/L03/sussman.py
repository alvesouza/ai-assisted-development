"""Sussman anomaly (AIMA 3rd ed., Figure 10.3/10.4, Exercise 10.7): breadth-first planner over the
Figure 10.3 action schemas, plus a check that each subgoal, once achieved, must be undone to reach the other.
Minimal subplans must be undone; the one exception borrows a step from the other subgoal.
Run: python sussman.py  (prints the plan; asserts the claims made in the L03 answer key)."""
from collections import deque
from itertools import permutations

BLOCKS = ("A", "B", "C")
INIT = frozenset({("On", "A", "Table"), ("On", "B", "Table"), ("On", "C", "A"),
                  ("Clear", "B"), ("Clear", "C")})
G1, G2 = ("On", "A", "B"), ("On", "B", "C")


def actions(s):
    """Yield (name, next_state) for every applicable ground action of Figure 10.3."""
    for b, x, y in permutations(BLOCKS + ("Table",), 3):          # b != x, b != y, x != y
        if b in BLOCKS and y in BLOCKS and {("On", b, x), ("Clear", b), ("Clear", y)} <= s:
            yield f"Move({b},{x},{y})", (s - {("On", b, x), ("Clear", y)}) | {("On", b, y), ("Clear", x)}
    for b, x in permutations(BLOCKS + ("Table",), 2):
        if b in BLOCKS and {("On", b, x), ("Clear", b)} <= s:
            yield f"MoveToTable({b},{x})", (s - {("On", b, x)}) | {("On", b, "Table"), ("Clear", x)}


def bfs(start, goal, keep=frozenset()):
    """Shortest plan from start to a state containing goal, visiting only states that contain keep."""
    q, seen = deque([(start, [])]), {start}
    while q:
        s, plan = q.popleft()
        if goal <= s:
            return plan, s
        for name, t in actions(s):
            if keep <= t and t not in seen:
                seen.add(t); q.append((t, plan + [name]))
    return None, None


if __name__ == "__main__":
    plan, _ = bfs(INIT, {G1, G2})
    print("plan:", plan)
    assert plan == ["MoveToTable(C,A)", "Move(B,Table,C)", "Move(A,Table,B)"]
    for first, second in ((G1, G2), (G2, G1)):
        p1, s1 = bfs(INIT, {first})
        p_keep, _ = bfs(s1, {first, second}, keep={first})
        p_any, _ = bfs(s1, {first, second})
        print(f"achieve {first} first: {p1}; keeping it true, reach both? {p_keep is not None}; "
              f"total with undo: {len(p1) + len(p_any)} steps")
        assert p_keep is None                 # the second subgoal cannot be reached without undoing the first
        # stronger: from EVERY reachable state where `first` holds, keeping it true never reaches both
        reach, q = {INIT}, deque([INIT])
        while q:
            for _, t in actions(q.popleft()):
                if t not in reach: reach.add(t); q.append(t)
        holders = [s for s in reach if first in s and second not in s]
        ok = [s for s in holders if bfs(s, {first, second}, keep={first})[0] is not None]
        print(f"  {len(holders)} reachable states with only {first}; {len(ok)} reach both while keeping it")
        if first == G1:
            assert not ok                     # every way of achieving On(A,B) first must be undone
        else:                                 # only a non-minimal plan for On(B,C) (C cleared first) works,
            assert len(ok) == 1 and ("On", "C", "Table") in ok[0]   # i.e. a step borrowed from the other subgoal
    print("sussman: all assertions passed")

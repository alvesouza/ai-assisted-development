"""Reproduce every checkable claim in the L03 (coding-agent anatomy) answer key.
Run: python Listas/check/L03-check.py  (stdlib only; runs the programs in Listas/check/L03/)."""
import itertools, pathlib, subprocess, sys

here = pathlib.Path(__file__).parent / "L03"

# Q5 (AIMA 10.2): applicable ground instances of Fly(p, from, to) in the given state (Figure 10.1 schema,
# no inequality precondition).
state = {("At", "P1", "JFK"), ("At", "P2", "SFO"), ("Plane", "P1"), ("Plane", "P2"),
         ("Airport", "JFK"), ("Airport", "SFO")}
objs = ["P1", "P2", "JFK", "SFO"]
fly = [(p, f, t) for p, f, t in itertools.product(objs, repeat=3)
       if {("At", p, f), ("Plane", p), ("Airport", f), ("Airport", t)} <= state]
assert sorted(fly) == [("P1", "JFK", "JFK"), ("P1", "JFK", "SFO"), ("P2", "SFO", "JFK"), ("P2", "SFO", "SFO")]

# Q3 (AIMA 2.6d): n bits of storage -> 2**n distinct bit patterns, i.e. at most 2**n programs.
assert [2 ** n for n in (1, 8, 10)] == [2, 256, 1024]

for prog in ("sussman.py", "chat_from_completion.py", "edit_tool.py"):
    r = subprocess.run([sys.executable, str(here / prog)], capture_output=True, text=True, cwd=here)
    print(r.stdout.strip().splitlines()[-1])
    assert r.returncode == 0, r.stderr
print("L03: all assertions passed")

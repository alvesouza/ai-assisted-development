"""Reproduce every number in the L04 (tool use and MCP) answer key and run the L04 programs.
Run: python Listas/check/L04-check.py [--mcp-python PATH]
The tool logic needs only the stdlib; server.py and stdio_probe.py need an interpreter with mcp>=2
(pass it with --mcp-python; they are skipped, and say so, otherwise)."""
import pathlib, subprocess, sys

def close(a, b, tol=1e-9): assert abs(a - b) <= tol, (a, b)

# Q5: standing cost of connected MCP servers (tools x tokens per definition).
servers = {"github": (40, 350), "database": (8, 250), "browser": (25, 300), "docs": (3, 200), "tracker": (30, 320)}
per = {k: n * t for k, (n, t) in servers.items()}
assert per == {"github": 14_000, "database": 2_000, "browser": 7_500, "docs": 600, "tracker": 9_600}
total = sum(per.values()); assert total == 33_700
close(total / 200_000, 0.1685)
T = 50
assert total * T == 1_685_000
P_IN, P_CW, P_CR = 3.0, 3.75, 0.30            # hypothetical USD per million tokens
close(total * T * P_IN / 1e6, 5.055)
cached = total * P_CW / 1e6 + (T - 1) * total * P_CR / 1e6
close(cached, 0.621765)
trimmed = 6 * 400 + per["docs"]; assert trimmed == 3_000
close(trimmed * T * P_IN / 1e6, 0.45)
close(1 - trimmed / total, 0.91098, 1e-5)
# Changing the tool list mid-session at turn 26 invalidates the cache: a second write, then reads.
mid = 2 * total * P_CW / 1e6 + (T - 2) * total * P_CR / 1e6
close(mid, 0.73803)

here = pathlib.Path(__file__).parent / "L04"
r = subprocess.run([sys.executable, str(here / "issues_tool.py")], capture_output=True, text=True, cwd=here)
assert r.returncode == 0, r.stderr; print(r.stdout.strip())
if "--mcp-python" in sys.argv:
    py = sys.argv[sys.argv.index("--mcp-python") + 1]
    for prog, args in (("server.py", ["--selftest"]), ("stdio_probe.py", [])):
        r = subprocess.run([py, str(here / prog), *args], capture_output=True, text=True, cwd=here, timeout=300)
        assert r.returncode == 0, r.stdout + r.stderr
        print(r.stdout.strip().splitlines()[-1])
else:
    print("skipped server.py and stdio_probe.py (no --mcp-python given)")
print("L04: all assertions passed")

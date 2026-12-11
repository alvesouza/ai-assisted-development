"""Reproduce every number and run every program in the L07 (testing AI-written code) answer key.
Run: python Listas/check/L07-check.py [python-with-hypothesis]
Needs: bash (Git Bash) for the blender regression script, dotnet for the C# demo, and an interpreter
with `hypothesis` for merge_props.py (default: this interpreter)."""
import math, pathlib, shutil, subprocess, sys

here = pathlib.Path(__file__).parent / "L07"
hyp_python = sys.argv[1] if len(sys.argv) > 1 else sys.executable


def close(a, b, tol=5e-5):
    assert abs(a - b) <= tol, (a, b)


# Q3 (PP Ex 18): terms of 0, 5, ..., 100
assert len(range(0, 101, 5)) == 21 == (100 - 0) // 5 + 1

# Q7: pass@k, unbiased estimator 1 - C(n-c, k)/C(n, k)
def pass_at_k(n, c, k):
    return 1.0 if n - c < k else 1 - math.comb(n - c, k) / math.comb(n, k)

close(pass_at_k(5, 2, 1), 0.4); close(pass_at_k(5, 2, 3), 0.9)
close(pass_at_k(10, 3, 1), 0.3); close(pass_at_k(10, 3, 5), 1 - 21 / 252); close(pass_at_k(10, 3, 5), 0.9167)
close(1 - (1 - 2 / 5) ** 3, 0.784)                    # naive plug-in estimate for n=5, c=2, k=3
close(pass_at_k(10, 5, 1), 0.5); close(pass_at_k(10, 5, 5), 1 - 1 / 252); close(pass_at_k(10, 5, 5), 0.9960)
assert pass_at_k(5, 2, 4) == 1.0                      # n - c = 3 < k = 4: some correct sample is always drawn

def run(cmd, cwd=here):
    r = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True)
    assert r.returncode == 0, (cmd, r.stdout, r.stderr)
    return r.stdout.strip()

print(run([sys.executable, "mutation.py"]).splitlines()[-1])
# Git Bash, not WSL's bash.exe that `bash` may resolve to on Windows
gitbash = next((b for b in (r"C:\Program Files\Git\bin\bash.exe", shutil.which("bash")) if b and pathlib.Path(b).exists()))
print(run([gitbash, "blender_test.sh", sys.executable.replace("\\", "/")]))
print(run([hyp_python, "merge_props.py"]).splitlines()[-1])
out = run(["dotnet", "run"], cwd=here / "overflow")
assert "a = 2147483647, a + 1 = -2147483648, (a + 1) <= a: True" in out
assert "checked(a + 1) throws OverflowException" in out and "DaysInMonth(1752, 9) = 30" in out
for d in ("bin", "obj"):
    shutil.rmtree(here / "overflow" / d, ignore_errors=True)
print("overflow (C#): output as asserted")
print("L07: all assertions passed")

"""Reproduce every number in the L02 (prompting and specs) answer key and run the spec-example tests.
Run: python Listas/check/L02-check.py  (stdlib only)."""
import math, pathlib, subprocess, sys

def close(a, b, tol): assert abs(a - b) <= tol, (a, b)

# Q3 (PP Ex 10): 4 GB tape vs a 1 Mbps line; courier at 3.5 mph.
bits = 4 * 8 * 10**9                          # decimal GB, as in the book's answer (32 x 10^9 bits)
t = bits / 10**6
assert t == 32_000
close(t / 3600, 8.889, 1e-3)
close(t / 3600 * 3.5, 31.11, 1e-2)            # miles the courier walks in that time
close(t / 3600 * 3.5 * 1.609344, 50.07, 1e-2) # same in km
bits_bin = 4 * 2**30 * 8                      # binary GiB
close(bits_bin / 10**6, 34_359.7, 0.1)
close(bits_bin / 10**6 / 3600, 9.544, 1e-3)
close(bits_bin / 10**6 / 3600 * 3.5, 33.40, 1e-2)
# Modern check: a 1 TB drive carried 10 km in 2 h vs a 1 Gbps link
close(8 * 10**12 / (2 * 3600) / 10**9, 1.111, 1e-3)   # courier's effective Gbps

# Q9: self-consistency, majority of 5 independent samples.
def maj(p, n=5):
    return sum(math.comb(n, k) * p**k * (1 - p)**(n - k) for k in range(n // 2 + 1, n + 1))
close(maj(0.6), 0.68256, 1e-6)
close(maj(0.4), 0.31744, 1e-6)
close(maj(0.8), 0.94208, 1e-6)
close(maj(0.6, 9), 0.73343, 1e-5)

r = subprocess.run([sys.executable, str(pathlib.Path(__file__).parent / "L02" / "test_spec_examples.py")],
                   capture_output=True, text=True)
assert r.returncode == 0, r.stderr
print(r.stdout.strip())
print("L02: all assertions passed")

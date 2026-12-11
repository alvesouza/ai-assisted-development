"""L02 Question 7: the spec's example table, executed. Each row is (argv, stdout, stderr, exit code).
Run: python test_spec_examples.py  (stdlib only; prints the number of passing rows)."""
import pathlib, subprocess, sys

PROG = [sys.executable, str(pathlib.Path(__file__).with_name("durcalc.py"))]
CASES = [  # copied from spec section 5 (worked examples); AC ids from section 4
    (["1h30m"], "5400\n", "", 0),                                                     # AC1
    (["45s"], "45\n", "", 0),                                                         # AC1
    (["2h"], "7200\n", "", 0),                                                        # AC1
    (["0s"], "0\n", "", 0),                                                           # AC1 boundary
    (["168h"], "604800\n", "", 0),                                                    # AC4 boundary
    (["abc"], "", "error: invalid duration 'abc' (expected e.g. 1h30m, 45s)\n", 2),   # AC2
    ([""], "", "error: invalid duration '' (expected e.g. 1h30m, 45s)\n", 2),         # AC2
    (["30m1h"], "", "error: invalid duration '30m1h' (expected e.g. 1h30m, 45s)\n", 2),  # AC2 order
    (["-5m"], "", "error: invalid duration '-5m' (expected e.g. 1h30m, 45s)\n", 2),   # AC2 sign
    (["169h"], "", "error: duration '169h' exceeds the maximum of 168h\n", 2),        # AC4
    ([], "", "usage: durcalc DURATION\n", 2),                                         # AC3
]

if __name__ == "__main__":
    for argv, out, err, code in CASES:
        r = subprocess.run(PROG + argv, capture_output=True, text=True)
        assert (r.stdout, r.stderr, r.returncode) == (out, err, code), (argv, r.stdout, r.stderr, r.returncode)
    print(f"spec examples: {len(CASES)} rows passed")

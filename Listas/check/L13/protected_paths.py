"""L13 Question 5: flag agent PRs that need a human, from `git diff --name-status` output.

Run: python Listas/check/L13/protected_paths.py
In CI: git diff --name-status origin/main...HEAD | python protected_paths.py -   (exit 1 = needs human)
"""
import sys
from pathlib import PurePosixPath

PROTECTED_TOP = {".github", "migrations"}     # protected anywhere at the repository root
TEST_DIRS = {"tests", "test"}                 # a test directory at any depth


def is_test(path: str) -> bool:
    p = PurePosixPath(path)
    return any(part in TEST_DIRS for part in p.parts[:-1]) or p.name.startswith("test_")


def reasons(name_status: str) -> list[str]:
    """Return one reason per protected change; empty list = no human gate needed.

    name_status: lines `STATUS<TAB>path` or `R<score><TAB>old<TAB>new` (renames and copies list both paths).
    """
    out = []
    for line in name_status.splitlines():
        if not line.strip():
            continue
        status, *paths = line.split("\t")
        for path in paths:                    # both sides of a rename are checked
            top = PurePosixPath(path).parts[0]
            if top in PROTECTED_TOP:
                out.append(f"protected path: {path}")
            elif is_test(path):
                kind = "deleted test" if status == "D" else "test changed"
                out.append(f"{kind}: {path}")
    return out


SAMPLE = "\n".join([
    "M\tsrc/orders/service.py",
    "M\ttests/test_orders.py",
    "D\ttests/test_refunds.py",
    "A\t.github/workflows/agent.yml",
    "M\tsrc/orders/tests/test_tax.py",
    "R100\tmigrations/0007_add_index.sql\tdb/0007_add_index.sql",
    "M\tdocs/README.md",
])

if __name__ == "__main__":
    text = sys.stdin.read() if sys.argv[1:] == ["-"] else SAMPLE
    found = reasons(text)
    print("Needs human review:" if found else "No protected changes.", *found, sep="\n  ")
    if text is SAMPLE:
        assert found == [
            "test changed: tests/test_orders.py",
            "deleted test: tests/test_refunds.py",
            "protected path: .github/workflows/agent.yml",
            "test changed: src/orders/tests/test_tax.py",
            "protected path: migrations/0007_add_index.sql",
        ], found
        # the rules file's startswith() version misses the nested test dir and the renamed migration
        naive = [l.split("\t")[-1] for l in SAMPLE.splitlines()
                 if l.split("\t")[-1].startswith((".github/", "tests/", "migrations/"))]
        assert naive == ["tests/test_orders.py", "tests/test_refunds.py", ".github/workflows/agent.yml"], naive
        print("protected_paths: sample flagged as expected (naive version misses 2 of 5)")
    sys.exit(1 if found else 0)

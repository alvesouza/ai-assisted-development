"""L08 Q6/Q7: two architecture fitness functions (FSA ch 6) over a module dependency graph.

deps[m] = set of modules that m depends on (efferent edges).
abstract[m], total[m] = abstract types and all types in module m.
Run: python fitness.py  (prints the metric table, then shows the cycle check failing).
"""
from graphlib import TopologicalSorter, CycleError


def metrics(deps, abstract, total):
    """Return {module: (Ca, Ce, I, A, D)} with I = Ce/(Ca+Ce), A = abstract/total, D = |A+I-1|."""
    ca = {m: sum(m in deps[o] for o in deps) for m in deps}
    out = {}
    for m in deps:
        ce = len(deps[m])
        i = ce / (ca[m] + ce) if ca[m] + ce else 0.0
        a = abstract[m] / total[m]
        out[m] = (ca[m], ce, i, a, abs(a + i - 1))
    return out


def fitness(deps, abstract, total, tol=0.5):
    """Fail on any dependency cycle; return the modules whose distance D exceeds tol."""
    TopologicalSorter(deps).prepare()          # raises CycleError if the graph has a cycle
    return sorted(m for m, (*_, d) in metrics(deps, abstract, total).items() if d > tol)


DEPS = {"Api": {"Orders", "Billing", "Contracts"},
        "Orders": {"Contracts", "Shared"},
        "Billing": {"Contracts", "Shared", "Orders"},
        "Contracts": set(), "Shared": set()}
ABSTRACT = {"Api": 0, "Orders": 1, "Billing": 1, "Contracts": 4, "Shared": 0}
TOTAL = {"Api": 4, "Orders": 8, "Billing": 6, "Contracts": 5, "Shared": 6}

if __name__ == "__main__":
    for m, (ca, ce, i, a, d) in metrics(DEPS, ABSTRACT, TOTAL).items():
        print(f"{m:9s} Ca={ca} Ce={ce} I={i:.4f} A={a:.4f} D={d:.4f}")
    print("fails D<=0.5:", fitness(DEPS, ABSTRACT, TOTAL))
    cyclic = {**DEPS, "Orders": DEPS["Orders"] | {"Billing"}}
    try:
        fitness(cyclic, ABSTRACT, TOTAL)
    except CycleError as e:
        print("cycle detected:", e.args[1])

"""L14 Q9: route each task kind to the cheapest configuration that passes its eval (rules/14 code pattern).
Run: python route.py"""
from math import sqrt


def route(task_kind: str, results: dict[str, dict[str, float]], floor: float = 0.9) -> str:
    """results[config] = {'pass_rate': .., 'cost_per_task': ..} measured on task_kind's eval."""
    ok = {c: r for c, r in results.items() if r["pass_rate"] >= floor}
    return min(ok, key=lambda c: ok[c]["cost_per_task"]) if ok else "escalate-to-human"


RESULTS = {
    "small-fix": {"S-low": {"pass_rate": 0.86, "cost_per_task": 0.04},
                  "M-medium": {"pass_rate": 0.94, "cost_per_task": 0.21},
                  "L-high": {"pass_rate": 0.96, "cost_per_task": 0.90}},
    "refactor": {"S-low": {"pass_rate": 0.42, "cost_per_task": 0.10},
                 "M-medium": {"pass_rate": 0.78, "cost_per_task": 0.65},
                 "L-high": {"pass_rate": 0.92, "cost_per_task": 2.40}},
}
VOLUME = {"small-fix": 400, "refactor": 60}
N_TASKS = 50

if __name__ == "__main__":
    for floor in (0.90, 0.95):
        print(floor, {k: route(k, r, floor) for k, r in RESULTS.items()})
    picks = {k: route(k, r) for k, r in RESULTS.items()}
    routed = sum(VOLUME[k] * RESULTS[k][picks[k]]["cost_per_task"] for k in VOLUME)
    all_l = sum(VOLUME[k] * RESULTS[k]["L-high"]["cost_per_task"] for k in VOLUME)
    print(f"monthly routed={routed:.2f} all-L={all_l:.2f} saving={all_l - routed:.2f} ({(all_l - routed) / all_l:.1%})")
    for k, c in (("small-fix", "S-low"), ("small-fix", "M-medium")):
        r = RESULTS[k][c]
        print(f"{k}/{c}: cost per solved task = {r['cost_per_task'] / r['pass_rate']:.4f}")
    p = RESULTS["small-fix"]["M-medium"]["pass_rate"]
    se = sqrt(p * (1 - p) / N_TASKS)
    print(f"M-medium small-fix: SE={se:.4f}, 95% CI=[{p - 1.96 * se:.4f}, {p + 1.96 * se:.4f}]")

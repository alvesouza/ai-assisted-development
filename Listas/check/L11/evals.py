"""L11: estimators used in the answer key (pass@k, pass^k, paired bootstrap, judge_pair)."""
from math import comb

import numpy as np


def pass_at_k(n: int, c: int, k: int) -> float:
    """Unbiased pass@k for one task: n samples, c of them correct (Chen et al. 2021)."""
    if n - c < k:
        return 1.0
    return 1.0 - comb(n - c, k) / comb(n, k)


def pass_hat_k(n: int, c: int, k: int) -> float:
    """Unbiased pass^k for one task: probability that k samples drawn without replacement all pass."""
    return comb(c, k) / comb(n, k)


def paired_bootstrap(a, b, reps: int = 10_000, seed: int = 0):
    """Mean of a-b and its 95% percentile bootstrap CI, resampling tasks with replacement."""
    rng = np.random.default_rng(seed)
    d = np.asarray(a, float) - np.asarray(b, float)
    idx = rng.integers(0, len(d), size=(reps, len(d)))
    means = d[idx].mean(axis=1)
    return d.mean(), np.percentile(means, [2.5, 97.5])


def judge_pair(first: str, second: str) -> str:
    """Combine a judge's verdicts in both orders. first: verdict with x in slot a;
    second: verdict with y in slot a. Returns 'x', 'y' or 'tie' (disagreement -> tie)."""
    v1 = {"a": "x", "b": "y", "tie": "tie"}[first]
    v2 = {"a": "y", "b": "x", "tie": "tie"}[second]
    return v1 if v1 == v2 else "tie"

"""Paired prompt-level bootstrap significance test comparing rankers without parametric assumptions."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Sequence

import numpy as np


@dataclass(frozen=True)
class PairedBootstrapResult:
    """Non-parametric paired delta, 95% confidence interval, win/tie/loss counts, and p-value."""

    model_a: str
    model_b: str
    n_prompts: int
    mean_delta: float
    ci_lower: float
    ci_upper: float
    p_value_two_sided: float
    wins_a: int
    ties: int
    wins_b: int


def run_paired_bootstrap_test(
    model_a: str,
    scores_a: Sequence[float],
    model_b: str,
    scores_b: Sequence[float],
    *,
    n_boot: int = 1000,
    seed: int = 101,
) -> PairedBootstrapResult:
    """Evaluate paired difference (scores_a - scores_b) via cluster/prompt bootstrap."""
    n = min(len(scores_a), len(scores_b))
    if n == 0:
        return PairedBootstrapResult(model_a, model_b, 0, 0.0, 0.0, 0.0, 1.0, 0, 0, 0)

    a = np.asarray(scores_a[:n], dtype=np.float64)
    b = np.asarray(scores_b[:n], dtype=np.float64)
    diffs = a - b
    obs_mean = float(np.mean(diffs))

    wins_a = int(np.sum(diffs > 1e-9))
    wins_b = int(np.sum(diffs < -1e-9))
    ties = n - wins_a - wins_b

    rng = np.random.default_rng(seed)
    boot_means = np.empty(n_boot, dtype=np.float64)
    for k in range(n_boot):
        idx = rng.integers(0, n, size=n)
        boot_means[k] = float(np.mean(diffs[idx]))

    ci_lo, ci_hi = np.percentile(boot_means, [2.5, 97.5])
    # Centered permutation-style bootstrap p-value under H0: E[diff] = 0
    centered = boot_means - obs_mean
    p_val = float(np.mean(np.abs(centered) >= abs(obs_mean)))
    p_val = max(1.0 / n_boot, min(1.0, p_val))

    return PairedBootstrapResult(
        model_a=model_a,
        model_b=model_b,
        n_prompts=n,
        mean_delta=round(obs_mean, 4),
        ci_lower=round(float(ci_lo), 4),
        ci_upper=round(float(ci_hi), 4),
        p_value_two_sided=round(p_val, 5),
        wins_a=wins_a,
        ties=ties,
        wins_b=wins_b,
    )

"""Out-of-fold K-fold calibration comparison across raw, Platt, and PAVA isotonic calibrators."""

from __future__ import annotations

from dataclasses import asdict, dataclass

import numpy as np

from rare_signal.probabilistic.calibration import (
    IsotonicCalibrator,
    PlattCalibrator,
    compute_ece_and_brier,
)


@dataclass(frozen=True)
class CalibratorComparisonReport:
    """Out-of-fold ECE and Brier comparison between raw, Platt, and Isotonic calibration."""

    folds: int
    samples: int
    raw_ece: float
    raw_brier: float
    platt_ece: float
    platt_brier: float
    isotonic_ece: float
    isotonic_brier: float
    recommended_calibrator: str

    def to_dict(self) -> dict[str, object]:
        return asdict(self)


def compare_calibrators_kfold(
    raw_probs: np.ndarray,
    labels: np.ndarray,
    *,
    n_folds: int = 5,
    seed: int = 101,
) -> CalibratorComparisonReport:
    """Compare out-of-fold Platt vs PAVA isotonic calibration without validation leakage."""
    n = len(raw_probs)
    if n < n_folds * 4:
        r_ece, r_brier = compute_ece_and_brier(raw_probs, labels)
        return CalibratorComparisonReport(
            folds=1,
            samples=n,
            raw_ece=r_ece,
            raw_brier=r_brier,
            platt_ece=r_ece,
            platt_brier=r_brier,
            isotonic_ece=r_ece,
            isotonic_brier=r_brier,
            recommended_calibrator="raw",
        )

    rng = np.random.default_rng(seed)
    perm = rng.permutation(n)
    fold_bounds = np.array_split(perm, n_folds)

    oof_platt = np.zeros(n, dtype=np.float64)
    oof_iso = np.zeros(n, dtype=np.float64)

    for fold_idx in range(n_folds):
        val_idx = fold_bounds[fold_idx]
        tr_idx = np.concatenate([fold_bounds[j] for j in range(n_folds) if j != fold_idx])

        pl = PlattCalibrator()
        pl.fit(raw_probs[tr_idx], labels[tr_idx])
        oof_platt[val_idx] = pl.transform(raw_probs[val_idx])

        iso = IsotonicCalibrator()
        iso.fit(raw_probs[tr_idx], labels[tr_idx])
        oof_iso[val_idx] = iso.transform(raw_probs[val_idx])

    raw_ece, raw_brier = compute_ece_and_brier(raw_probs, labels)
    pl_ece, pl_brier = compute_ece_and_brier(oof_platt, labels)
    iso_ece, iso_brier = compute_ece_and_brier(oof_iso, labels)

    best = min(
        [("raw", raw_brier), ("platt", pl_brier), ("isotonic", iso_brier)],
        key=lambda kv: kv[1],
    )[0]

    return CalibratorComparisonReport(
        folds=n_folds,
        samples=n,
        raw_ece=raw_ece,
        raw_brier=raw_brier,
        platt_ece=pl_ece,
        platt_brier=pl_brier,
        isotonic_ece=iso_ece,
        isotonic_brier=iso_brier,
        recommended_calibrator=best,
    )

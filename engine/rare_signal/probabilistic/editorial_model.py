"""Calibrated Joint Ranker blending Empirical Bayes, Ordinal Proportional-Odds, and Calibration."""

from __future__ import annotations

import numpy as np

from rare_signal.probabilistic.baselines import ComponentPredictions
from rare_signal.probabilistic.calibration import IsotonicCalibrator, PlattCalibrator
from rare_signal.probabilistic.empirical_bayes import EmpiricalBayesRanker
from rare_signal.probabilistic.ordinal_model import OptimizerTraceEntry, OrdinalHierarchicalRanker


class CalibratedJointRanker:
    """Combines Empirical Bayes shrinkage and Ordinal Hierarchical models with post-hoc calibration."""

    def __init__(self, *, seed: int = 101) -> None:
        self.seed = seed
        self.eb = EmpiricalBayesRanker(seed=seed)
        self.ordinal = OrdinalHierarchicalRanker(seed=seed)
        self.acc_calibrator = PlattCalibrator()
        self.top_calibrator = IsotonicCalibrator()
        self.blend_weight_ord: float = 0.65
        self.is_fitted: bool = False

    def fit(
        self,
        train_x: np.ndarray,
        train_cats: list[str],
        train_acc: np.ndarray,
        train_tier: np.ndarray,
        train_top: np.ndarray,
        train_weights: np.ndarray,
        val_x: np.ndarray,
        val_cats: list[str],
        val_acc: np.ndarray,
        val_top: np.ndarray,
    ) -> list[OptimizerTraceEntry]:
        self.eb.fit(train_x, train_cats, train_acc, train_tier, train_top, sample_weights=train_weights)
        trace = self.ordinal.fit(
            train_x, train_cats, train_acc, train_tier, train_top, sample_weights=train_weights
        )

        # Calibrate strictly on held-out validation split (zero training-set leakage)
        if len(val_x) > 0:
            raw_val = self._predict_uncalibrated(val_x, val_cats)
            self.acc_calibrator.fit(raw_val.p_accepted, val_acc)
            acc_mask = val_acc > 0.5
            if np.sum(acc_mask) >= 10:
                self.top_calibrator.fit(raw_val.p_top_given_accepted[acc_mask], val_top[acc_mask])
        self.is_fitted = True
        return trace

    def _predict_uncalibrated(self, features: np.ndarray, categories: list[str]) -> ComponentPredictions:
        eb_pred = self.eb.predict(features, categories)
        ord_pred = self.ordinal.predict(features, categories)
        w = self.blend_weight_ord

        p_acc = w * ord_pred.p_accepted + (1.0 - w) * eb_pred.p_accepted
        p_tier = w * ord_pred.p_tier_given_accepted + (1.0 - w) * eb_pred.p_tier_given_accepted
        p_tier = p_tier / np.sum(p_tier, axis=1, keepdims=True)
        p_top = w * ord_pred.p_top_given_accepted + (1.0 - w) * eb_pred.p_top_given_accepted

        # Combine aleatoric std with inter-model epistemic disagreement
        acc_std = np.sqrt(
            0.5 * (ord_pred.p_accepted_std**2 + eb_pred.p_accepted_std**2)
            + 0.25 * (ord_pred.p_accepted - eb_pred.p_accepted) ** 2
        )
        top_std = np.sqrt(
            0.5 * (ord_pred.p_top_std**2 + eb_pred.p_top_std**2)
            + 0.25 * (ord_pred.p_top_given_accepted - eb_pred.p_top_given_accepted) ** 2
        )
        return ComponentPredictions(
            p_accepted=p_acc,
            p_tier_given_accepted=p_tier,
            p_top_given_accepted=p_top,
            p_accepted_std=acc_std,
            p_top_std=top_std,
        )

    def predict(self, features: np.ndarray, categories: list[str]) -> ComponentPredictions:
        if features.shape[0] == 0:
            return ComponentPredictions(
                p_accepted=np.zeros(0),
                p_tier_given_accepted=np.zeros((0, 5)),
                p_top_given_accepted=np.zeros(0),
                p_accepted_std=np.zeros(0),
                p_top_std=np.zeros(0),
            )
        raw = self._predict_uncalibrated(features, categories)
        cal_acc = self.acc_calibrator.transform(raw.p_accepted)
        cal_top = self.top_calibrator.transform(raw.p_top_given_accepted)
        # Ensure top tier probability aligns gently with calibrated top probability
        p_tier = raw.p_tier_given_accepted.copy()
        p_tier[:, 4] = 0.6 * p_tier[:, 4] + 0.4 * cal_top
        p_tier = p_tier / np.sum(p_tier, axis=1, keepdims=True)
        return ComponentPredictions(
            p_accepted=cal_acc,
            p_tier_given_accepted=p_tier,
            p_top_given_accepted=cal_top,
            p_accepted_std=raw.p_accepted_std,
            p_top_std=raw.p_top_std,
        )

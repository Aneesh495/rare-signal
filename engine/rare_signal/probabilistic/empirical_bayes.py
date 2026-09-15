"""Empirical Bayes hierarchical shrinkage model with topic-specific partial pooling."""

from __future__ import annotations

from dataclasses import dataclass
import math

import numpy as np

from rare_signal.probabilistic.baselines import ComponentPredictions


def _sigmoid(x: np.ndarray) -> np.ndarray:
    clipped = np.clip(x, -30.0, 30.0)
    return 1.0 / (1.0 + np.exp(-clipped))


@dataclass
class CategoryPosterior:
    """Shrunk Empirical Bayes priors for one prompt category."""

    category: str
    sample_count: int
    accepted_rate_shrunk: float
    tier_probs_shrunk: tuple[float, ...]
    top_rate_shrunk: float
    shrinkage_weight: float


class EmpiricalBayesRanker:
    """James-Stein / Dirichlet-Multinomial hierarchical shrinkage model across categories."""

    def __init__(self, *, prior_strength: float = 20.0, seed: int = 101) -> None:
        self.prior_strength = prior_strength
        self.seed = seed
        self.global_acc_rate: float = 0.85
        self.global_tier_probs: np.ndarray = np.array([0.2, 0.25, 0.25, 0.2, 0.1])
        self.global_top_rate: float = 0.12
        self.category_posteriors: dict[str, CategoryPosterior] = {}
        self.w_acc: np.ndarray = np.zeros(14, dtype=np.float64)
        self.w_tier: np.ndarray = np.zeros(14, dtype=np.float64)
        self.w_top: np.ndarray = np.zeros(14, dtype=np.float64)
        self.is_fitted: bool = False

    def fit(
        self,
        features: np.ndarray,
        categories: list[str],
        y_accepted: np.ndarray,
        y_tier: np.ndarray,  # 0..4 for accepted, -1 for rejected
        y_top: np.ndarray,
        sample_weights: np.ndarray | None = None,
    ) -> dict[str, float]:
        """Estimate hierarchical topic-shrunk posteriors and ridge-shrunk feature weights."""
        n = features.shape[0]
        if n == 0:
            raise ValueError("Cannot fit EmpiricalBayesRanker on empty data")

        sw = sample_weights if sample_weights is not None else np.ones(n, dtype=np.float64)
        sw = sw / max(1e-9, float(np.mean(sw)))

        # 1. Global empirical priors
        self.global_acc_rate = float(np.clip(np.average(y_accepted, weights=sw), 0.05, 0.98))
        acc_mask = y_accepted > 0.5
        if np.any(acc_mask):
            tier_counts = np.zeros(5, dtype=np.float64)
            for t_idx in range(5):
                tier_counts[t_idx] = float(np.sum(sw[acc_mask & (y_tier == t_idx)]))
            self.global_tier_probs = (tier_counts + 1.0) / (np.sum(tier_counts) + 5.0)
            self.global_top_rate = float(
                np.clip(np.average(y_top[acc_mask], weights=sw[acc_mask]), 0.02, 0.6)
            )

        # 2. Topic-specific James-Stein / Dirichlet-Multinomial shrinkage
        self.category_posteriors.clear()
        for cat in sorted(set(categories)):
            c_mask = np.array([c == cat for c in categories], dtype=bool)
            n_c = float(np.sum(sw[c_mask]))
            shrink = n_c / (n_c + self.prior_strength)
            acc_c = float(np.average(y_accepted[c_mask], weights=sw[c_mask]))
            acc_shrunk = shrink * acc_c + (1.0 - shrink) * self.global_acc_rate

            c_acc_mask = c_mask & acc_mask
            if np.any(c_acc_mask):
                t_c = np.zeros(5, dtype=np.float64)
                for t_idx in range(5):
                    t_c[t_idx] = float(np.sum(sw[c_acc_mask & (y_tier == t_idx)]))
                alpha_post = self.prior_strength * self.global_tier_probs + t_c
                tier_shrunk = alpha_post / np.sum(alpha_post)
                top_c = float(np.average(y_top[c_acc_mask], weights=sw[c_acc_mask]))
                top_shrunk = shrink * top_c + (1.0 - shrink) * self.global_top_rate
            else:
                tier_shrunk = self.global_tier_probs.copy()
                top_shrunk = self.global_top_rate

            self.category_posteriors[cat] = CategoryPosterior(
                category=cat,
                sample_count=int(np.sum(c_mask)),
                accepted_rate_shrunk=round(acc_shrunk, 6),
                tier_probs_shrunk=tuple(round(float(x), 6) for x in tier_shrunk),
                top_rate_shrunk=round(top_shrunk, 6),
                shrinkage_weight=round(shrink, 6),
            )

        # 3. Ridge-regularized empirical Bayes linear weights around centered features
        ridge_lam = 12.0
        x_mean = np.mean(features, axis=0)
        xc = features - x_mean
        w_diag = sw[:, None]
        xtx = xc.T @ (xc * w_diag) + ridge_lam * np.eye(features.shape[1])

        self.w_acc = np.linalg.solve(xtx, xc.T @ (sw * (y_accepted - self.global_acc_rate)))
        if np.any(acc_mask):
            xc_acc = xc[acc_mask]
            sw_acc = sw[acc_mask]
            xtx_acc = xc_acc.T @ (xc_acc * sw_acc[:, None]) + ridge_lam * np.eye(features.shape[1])
            tier_norm = (y_tier[acc_mask].astype(np.float64) / 4.0)
            self.w_tier = np.linalg.solve(
                xtx_acc, xc_acc.T @ (sw_acc * (tier_norm - float(np.mean(tier_norm))))
            )
            self.w_top = np.linalg.solve(
                xtx_acc, xc_acc.T @ (sw_acc * (y_top[acc_mask] - self.global_top_rate))
            )

        self._feature_mean = x_mean
        self.is_fitted = True
        return {
            "global_acc_rate": round(self.global_acc_rate, 6),
            "global_top_rate": round(self.global_top_rate, 6),
            "categories_fitted": float(len(self.category_posteriors)),
        }

    def predict(self, features: np.ndarray, categories: list[str]) -> ComponentPredictions:
        n = features.shape[0]
        if n == 0:
            return ComponentPredictions(
                p_accepted=np.zeros(0),
                p_tier_given_accepted=np.zeros((0, 5)),
                p_top_given_accepted=np.zeros(0),
                p_accepted_std=np.zeros(0),
                p_top_std=np.zeros(0),
            )
        if not self.is_fitted:
            raise RuntimeError("EmpiricalBayesRanker must be fitted before predict()")

        xc = features - self._feature_mean
        acc_lin = xc @ self.w_acc
        tier_lin = xc @ self.w_tier
        top_lin = xc @ self.w_top

        p_acc = np.zeros(n, dtype=np.float64)
        p_tier = np.zeros((n, 5), dtype=np.float64)
        p_top = np.zeros(n, dtype=np.float64)
        p_acc_std = np.zeros(n, dtype=np.float64)
        p_top_std = np.zeros(n, dtype=np.float64)

        centers = np.array([0.0, 0.25, 0.5, 0.75, 1.0], dtype=np.float64)
        for i in range(n):
            post = self.category_posteriors.get(categories[i])
            base_acc = post.accepted_rate_shrunk if post else self.global_acc_rate
            base_top = post.top_rate_shrunk if post else self.global_top_rate
            base_tier = np.array(
                post.tier_probs_shrunk if post else self.global_tier_probs,
                dtype=np.float64,
            )
            n_eff = (post.sample_count + self.prior_strength) if post else self.prior_strength

            logit_acc = math.log(max(1e-4, base_acc) / max(1e-4, 1.0 - base_acc)) + 3.2 * float(acc_lin[i])
            p_a = float(_sigmoid(np.array([logit_acc]))[0])
            # Gate strongly on deterministic eligibility feature (index 1)
            if features[i, 1] < 0.5:
                p_a *= 0.18
            p_acc[i] = max(0.01, min(0.99, p_a))

            latent = max(0.02, min(0.98, 0.52 + 1.65 * float(tier_lin[i])))
            kernel = np.exp(-10.0 * (latent - centers) ** 2)
            probs_i = base_tier * kernel
            s = float(np.sum(probs_i))
            p_tier[i] = probs_i / s if s > 0 else self.global_tier_probs

            logit_top = math.log(max(1e-4, base_top) / max(1e-4, 1.0 - base_top)) + 4.0 * float(top_lin[i])
            p_top[i] = max(0.005, min(0.96, float(_sigmoid(np.array([logit_top]))[0])))

            # Posterior Beta standard deviation reflects topic sample count uncertainty
            p_acc_std[i] = round(math.sqrt(p_acc[i] * (1.0 - p_acc[i]) / max(4.0, n_eff)), 6)
            p_top_std[i] = round(math.sqrt(p_top[i] * (1.0 - p_top[i]) / max(4.0, n_eff)), 6)

        return ComponentPredictions(
            p_accepted=p_acc,
            p_tier_given_accepted=p_tier,
            p_top_given_accepted=p_top,
            p_accepted_std=p_acc_std,
            p_top_std=p_top_std,
        )

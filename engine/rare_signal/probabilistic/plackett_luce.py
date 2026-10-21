"""Plackett-Luce listwise editorial preference estimator with Gaussian prior and Fisher CIs.

Models annotator top-tier rankings over valid candidates for a prompt using
a Plackett-Luce / Luce axiom choice distribution parameterized linearly in
candidate feature vectors, fitted via regularized L-BFGS-B.
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field
from typing import Sequence

import numpy as np
from scipy.optimize import minimize

from rare_signal.probabilistic.features import FEATURE_NAMES


@dataclass(frozen=True)
class PlackettLuceDiagnostics:
    """Convergence and fit summary for a fitted Plackett-Luce estimator."""

    log_likelihood: float
    null_log_likelihood: float
    mcfadden_r2: float
    mean_top1_prob: float
    n_lists: int
    n_comparisons: int
    iterations: int
    converged: bool
    feature_weights: dict[str, float]
    feature_se: dict[str, float]


@dataclass(frozen=True)
class RankedEditorialChoice:
    """Listwise preference probability and worth score for one candidate."""

    canonical_id: str
    worth_logit: float
    choice_probability: float
    worth_std: float
    ci_lower_prob: float
    ci_upper_prob: float


@dataclass
class EditorialListSample:
    """Ordered annotator ranking for a single prompt candidate set."""

    prompt_id: str
    candidate_ids: tuple[str, ...]
    features: np.ndarray  # shape (n_candidates, n_features)
    ordered_indices: tuple[int, ...]  # indices ordered from best editorial tier to worst
    weight: float = 1.0


@dataclass
class PlackettLuceRanker:
    """Feature-parameterized Plackett-Luce listwise choice model."""

    l2_penalty: float = 1.5
    max_iter: int = 120
    weights: np.ndarray = field(default_factory=lambda: np.zeros(len(FEATURE_NAMES), dtype=np.float64))
    cov_diag: np.ndarray = field(default_factory=lambda: np.ones(len(FEATURE_NAMES), dtype=np.float64))
    diagnostics: PlackettLuceDiagnostics | None = None

    def fit(self, samples: Sequence[EditorialListSample]) -> PlackettLuceDiagnostics:
        """Fit theta by maximizing L2-regularized Plackett-Luce listwise log-likelihood."""
        if not samples:
            dim = len(FEATURE_NAMES)
            self.weights = np.zeros(dim, dtype=np.float64)
            self.cov_diag = np.ones(dim, dtype=np.float64)
            self.diagnostics = PlackettLuceDiagnostics(
                log_likelihood=0.0,
                null_log_likelihood=0.0,
                mcfadden_r2=0.0,
                mean_top1_prob=0.0,
                n_lists=0,
                n_comparisons=0,
                iterations=0,
                converged=True,
                feature_weights={k: 0.0 for k in FEATURE_NAMES},
                feature_se={k: 1.0 for k in FEATURE_NAMES},
            )
            return self.diagnostics

        dim = samples[0].features.shape[1]
        theta0 = np.zeros(dim, dtype=np.float64)

        def neg_ll_and_grad(theta: np.ndarray) -> tuple[float, np.ndarray]:
            nll = 0.5 * self.l2_penalty * float(np.dot(theta, theta))
            grad = self.l2_penalty * theta.copy()

            for smp in samples:
                logits = smp.features @ theta
                # Ordered choice prefix: each rank step k draws from remaining tail
                order = smp.ordered_indices
                m = len(order)
                if m <= 1:
                    continue
                for k in range(m - 1):
                    rem_idx = list(order[k:])
                    rem_logits = logits[rem_idx]
                    max_l = float(np.max(rem_logits))
                    exp_l = np.exp(rem_logits - max_l)
                    denom = float(np.sum(exp_l))
                    probs = exp_l / denom
                    chosen_pos = 0  # rem_idx[0] is order[k]
                    nll -= smp.weight * float(np.log(max(probs[chosen_pos], 1e-12)))

                    # Gradient contribution: w * (E_probs[x] - x_chosen)
                    rem_feats = smp.features[rem_idx]
                    expected_x = probs @ rem_feats
                    chosen_x = rem_feats[chosen_pos]
                    grad += smp.weight * (expected_x - chosen_x)
            return nll, grad

        res = minimize(
            neg_ll_and_grad,
            theta0,
            method="L-BFGS-B",
            jac=True,
            options={"maxiter": self.max_iter, "ftol": 1e-8},
        )
        self.weights = np.asarray(res.x, dtype=np.float64)
        self.cov_diag = self._estimate_diagonal_cov(samples, self.weights)

        ll = self._eval_log_likelihood(samples, self.weights)
        null_ll = self._eval_log_likelihood(samples, np.zeros(dim, dtype=np.float64))
        mcfadden = 1.0 - (ll / null_ll) if abs(null_ll) > 1e-12 else 0.0
        top1_probs: list[float] = []
        n_comp = 0
        for smp in samples:
            if len(smp.ordered_indices) <= 1:
                continue
            n_comp += len(smp.ordered_indices) - 1
            probs = self.predict_list_probs(smp.features)
            top1_probs.append(float(probs[smp.ordered_indices[0]]))

        fnames = FEATURE_NAMES[:dim] if dim <= len(FEATURE_NAMES) else tuple(f"f_{i}" for i in range(dim))
        diag = PlackettLuceDiagnostics(
            log_likelihood=round(float(ll), 6),
            null_log_likelihood=round(float(null_ll), 6),
            mcfadden_r2=round(float(mcfadden), 6),
            mean_top1_prob=round(float(np.mean(top1_probs)) if top1_probs else 0.0, 6),
            n_lists=len(samples),
            n_comparisons=n_comp,
            iterations=int(getattr(res, "nit", 0)),
            converged=bool(getattr(res, "success", False)),
            feature_weights={fnames[i]: round(float(self.weights[i]), 6) for i in range(dim)},
            feature_se={fnames[i]: round(float(math.sqrt(max(self.cov_diag[i], 1e-9))), 6) for i in range(dim)},
        )
        self.diagnostics = diag
        return diag

    def _eval_log_likelihood(self, samples: Sequence[EditorialListSample], theta: np.ndarray) -> float:
        ll = 0.0
        for smp in samples:
            order = smp.ordered_indices
            if len(order) <= 1:
                continue
            logits = smp.features @ theta
            for k in range(len(order) - 1):
                rem = list(order[k:])
                rl = logits[rem]
                ml = float(np.max(rl))
                lse = ml + math.log(float(np.sum(np.exp(rl - ml))))
                ll += smp.weight * float(rl[0] - lse)
        return ll

    def _estimate_diagonal_cov(self, samples: Sequence[EditorialListSample], theta: np.ndarray) -> np.ndarray:
        """Estimate diagonal inverse Fisher information (Laplace variance)."""
        dim = len(theta)
        hess_diag = np.full(dim, self.l2_penalty, dtype=np.float64)
        for smp in samples:
            order = smp.ordered_indices
            if len(order) <= 1:
                continue
            logits = smp.features @ theta
            for k in range(len(order) - 1):
                rem = list(order[k:])
                rl = logits[rem]
                ml = float(np.max(rl))
                exp_l = np.exp(rl - ml)
                probs = exp_l / float(np.sum(exp_l))
                rem_feats = smp.features[rem]
                mean_x = probs @ rem_feats
                sq_diff = (rem_feats - mean_x) ** 2
                hess_diag += smp.weight * (probs @ sq_diff)
        return 1.0 / np.maximum(hess_diag, 1e-6)

    def predict_list_probs(self, features: np.ndarray) -> np.ndarray:
        """Return softmax choice probabilities over a prompt's candidate matrix."""
        if features.shape[0] == 0:
            return np.zeros(0, dtype=np.float64)
        logits = features @ self.weights[: features.shape[1]]
        max_l = float(np.max(logits))
        exp_l = np.exp(logits - max_l)
        return exp_l / float(np.sum(exp_l))

    def predict_pairwise_win_prob(self, feat_a: np.ndarray, feat_b: np.ndarray) -> float:
        """Return Bradley-Terry pairwise win probability P(A preferred over B)."""
        diff = float(np.dot(feat_a - feat_b, self.weights[: feat_a.shape[0]]))
        diff = max(-30.0, min(30.0, diff))
        return 1.0 / (1.0 + math.exp(-diff))

    def rank_candidates(
        self,
        candidate_ids: Sequence[str],
        features: np.ndarray,
    ) -> list[RankedEditorialChoice]:
        """Rank candidates by choice probability with delta-method standard error intervals."""
        if len(candidate_ids) == 0:
            return []
        probs = self.predict_list_probs(features)
        dim = min(features.shape[1], len(self.weights))
        logits = features[:, :dim] @ self.weights[:dim]
        cov = self.cov_diag[:dim]
        logit_stds = np.sqrt(np.sum((features[:, :dim] ** 2) * cov[None, :], axis=1))

        ranked: list[RankedEditorialChoice] = []
        for idx, cid in enumerate(candidate_ids):
            p = float(probs[idx])
            s_log = float(logit_stds[idx])
            # Delta-method probability standard error via logistic slope p*(1-p)
            p_se = p * (1.0 - p) * s_log
            lo = max(0.0, p - 1.96 * p_se)
            hi = min(1.0, p + 1.96 * p_se)
            ranked.append(
                RankedEditorialChoice(
                    canonical_id=cid,
                    worth_logit=round(float(logits[idx]), 6),
                    choice_probability=round(p, 6),
                    worth_std=round(s_log, 6),
                    ci_lower_prob=round(lo, 6),
                    ci_upper_prob=round(hi, 6),
                )
            )
        ranked.sort(key=lambda r: (-r.choice_probability, r.canonical_id))
        return ranked

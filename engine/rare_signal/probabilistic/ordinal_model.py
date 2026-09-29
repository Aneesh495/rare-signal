"""Ordinal hierarchical proportional-odds and logistic models with logged optimizer updates."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
from scipy.optimize import minimize

from rare_signal.probabilistic.baselines import ComponentPredictions
from rare_signal.probabilistic.laplace_posterior import LaplacePosterior


def _sigmoid(x: np.ndarray) -> np.ndarray:
    return 1.0 / (1.0 + np.exp(-np.clip(x, -30.0, 30.0)))


@dataclass(frozen=True)
class OptimizerTraceEntry:
    """Single logged optimizer step for exact reproducibility and auditability."""

    seed: int
    head: str
    step: int
    loss: float
    grad_norm: float


class OrdinalHierarchicalRanker:
    """Fits hierarchical logistic acceptance, proportional-odds tier, and top-editorial heads."""

    def __init__(self, *, l2_reg: float = 3.0, topic_reg: float = 8.0, seed: int = 101) -> None:
        self.l2_reg = l2_reg
        self.topic_reg = topic_reg
        self.seed = seed
        self.categories: list[str] = []
        self.cat_to_idx: dict[str, int] = {}
        self.w_acc: np.ndarray = np.zeros(0)
        self.b_acc: float = 0.0
        self.u_acc: np.ndarray = np.zeros(0)

        self.w_ord: np.ndarray = np.zeros(0)
        self.u_ord: np.ndarray = np.zeros(0)
        self.thresholds: np.ndarray = np.zeros(4)  # alpha_1 < alpha_2 < alpha_3 < alpha_4

        self.w_top: np.ndarray = np.zeros(0)
        self.b_top: float = 0.0
        self.u_top: np.ndarray = np.zeros(0)

        self.feat_mean: np.ndarray = np.zeros(0)
        self.feat_std: np.ndarray = np.ones(0)
        self.laplace_acc: LaplacePosterior | None = None
        self.laplace_top: LaplacePosterior | None = None
        self.trace: list[OptimizerTraceEntry] = []
        self.is_fitted: bool = False

    def _standardize(self, x: np.ndarray) -> np.ndarray:
        return (x - self.feat_mean) / self.feat_std

    def _fit_binary_hierarchical(
        self,
        head_name: str,
        x: np.ndarray,
        cat_idx: np.ndarray,
        y: np.ndarray,
        sw: np.ndarray,
        rng: np.random.Generator,
    ) -> tuple[np.ndarray, float, np.ndarray]:
        n, d = x.shape
        c_count = len(self.categories)
        theta0 = np.concatenate([
            rng.normal(0.0, 0.05, size=d),
            np.array([0.0]),
            np.zeros(c_count, dtype=np.float64),
        ])
        step_counter = [0]

        def obj_and_grad(theta: np.ndarray) -> tuple[float, np.ndarray]:
            w = theta[:d]
            b = theta[d]
            u = theta[d + 1 :]
            logits = x @ w + b + u[cat_idx]
            p = _sigmoid(logits)
            eps = 1e-9
            bce = -np.sum(sw * (y * np.log(p + eps) + (1.0 - y) * np.log(1.0 - p + eps))) / max(1.0, float(np.sum(sw)))
            reg = 0.5 * (self.l2_reg / n) * float(np.sum(w * w)) + 0.5 * (self.topic_reg / n) * float(np.sum(u * u))
            loss = float(bce + reg)

            diff = sw * (p - y) / max(1.0, float(np.sum(sw)))
            grad_w = x.T @ diff + (self.l2_reg / n) * w
            grad_b = float(np.sum(diff))
            grad_u = np.bincount(cat_idx, weights=diff, minlength=c_count) + (self.topic_reg / n) * u
            grad = np.concatenate([grad_w, np.array([grad_b]), grad_u])

            step_counter[0] += 1
            if step_counter[0] == 1 or step_counter[0] % 10 == 0:
                self.trace.append(
                    OptimizerTraceEntry(
                        seed=self.seed,
                        head=head_name,
                        step=step_counter[0],
                        loss=round(loss, 6),
                        grad_norm=round(float(np.linalg.norm(grad)), 6),
                    )
                )
            return loss, grad

        res = minimize(obj_and_grad, theta0, method="L-BFGS-B", jac=True, options={"maxiter": 80})
        theta_opt = res.x
        self.trace.append(
            OptimizerTraceEntry(
                seed=self.seed,
                head=head_name,
                step=step_counter[0] + 1,
                loss=round(float(res.fun), 6),
                grad_norm=round(float(np.linalg.norm(res.jac)), 6),
            )
        )
        return theta_opt[:d], float(theta_opt[d]), theta_opt[d + 1 :]

    def _fit_ordinal_proportional_odds(
        self,
        x: np.ndarray,
        cat_idx: np.ndarray,
        y_tier: np.ndarray,  # 0..4
        sw: np.ndarray,
        rng: np.random.Generator,
    ) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
        """Fit cumulative logit model P(T <= k | x) = sigmoid(alpha_k - eta_i) with ordered alpha_k."""
        n, d = x.shape
        c_count = len(self.categories)
        # Parameterization: [w (d), u (c_count), alpha_0 (1), log_deltas (3)]
        theta0 = np.concatenate([
            rng.normal(0.0, 0.05, size=d),
            np.zeros(c_count, dtype=np.float64),
            np.array([-1.5, 0.0, 0.0, 0.0]),
        ])
        step_counter = [0]
        sw_sum = max(1.0, float(np.sum(sw)))

        def unpack_thresholds(raw_th: np.ndarray) -> np.ndarray:
            a0 = raw_th[0]
            deltas = np.exp(np.clip(raw_th[1:], -6.0, 4.0))
            return np.array([
                a0,
                a0 + deltas[0],
                a0 + deltas[0] + deltas[1],
                a0 + deltas[0] + deltas[1] + deltas[2],
            ])

        def obj_and_grad(theta: np.ndarray) -> tuple[float, np.ndarray]:
            w = theta[:d]
            u = theta[d : d + c_count]
            raw_th = theta[d + c_count :]
            alphas = unpack_thresholds(raw_th)
            eta = x @ w + u[cat_idx]  # (n,)

            # Cumulative probs P(T <= k) for k=0..3
            cum = _sigmoid(alphas[None, :] - eta[:, None])  # (n, 4)
            p0 = cum[:, 0]
            p1 = cum[:, 1] - cum[:, 0]
            p2 = cum[:, 2] - cum[:, 1]
            p3 = cum[:, 3] - cum[:, 2]
            p4 = 1.0 - cum[:, 3]
            probs = np.clip(np.column_stack([p0, p1, p2, p3, p4]), 1e-8, 1.0)

            chosen = probs[np.arange(n), y_tier]
            nll = -float(np.sum(sw * np.log(chosen))) / sw_sum
            reg = 0.5 * (self.l2_reg / n) * float(np.sum(w * w)) + 0.5 * (self.topic_reg / n) * float(np.sum(u * u))
            loss = nll + reg

            # Analytic gradient via cumulative logits
            # dL/dcum[:, k] for k in 0..3
            dcum = np.zeros((n, 4), dtype=np.float64)
            for k in range(4):
                is_k = (y_tier == k).astype(np.float64)
                is_kp1 = (y_tier == (k + 1)).astype(np.float64)
                dcum[:, k] = (-is_k / probs[:, k] + is_kp1 / probs[:, k + 1]) * sw / sw_sum

            d_z = dcum * cum * (1.0 - cum)  # (n, 4)
            d_eta = -np.sum(d_z, axis=1)
            grad_w = x.T @ d_eta + (self.l2_reg / n) * w
            grad_u = np.bincount(cat_idx, weights=d_eta, minlength=c_count) + (self.topic_reg / n) * u

            d_alpha = np.sum(d_z, axis=0)  # (4,)
            deltas = np.exp(np.clip(raw_th[1:], -6.0, 4.0))
            grad_a0 = float(np.sum(d_alpha))
            grad_d1 = float(np.sum(d_alpha[1:]) * deltas[0])
            grad_d2 = float(np.sum(d_alpha[2:]) * deltas[1])
            grad_d3 = float(d_alpha[3] * deltas[2])
            grad_th = np.array([grad_a0, grad_d1, grad_d2, grad_d3], dtype=np.float64)

            grad = np.concatenate([grad_w, grad_u, grad_th])
            step_counter[0] += 1
            if step_counter[0] == 1 or step_counter[0] % 10 == 0:
                self.trace.append(
                    OptimizerTraceEntry(
                        seed=self.seed,
                        head="ordinal_tier",
                        step=step_counter[0],
                        loss=round(loss, 6),
                        grad_norm=round(float(np.linalg.norm(grad)), 6),
                    )
                )
            return loss, grad

        res = minimize(obj_and_grad, theta0, method="L-BFGS-B", jac=True, options={"maxiter": 90})
        th_opt = res.x
        alphas_opt = unpack_thresholds(th_opt[d + c_count :])
        self.trace.append(
            OptimizerTraceEntry(
                seed=self.seed,
                head="ordinal_tier",
                step=step_counter[0] + 1,
                loss=round(float(res.fun), 6),
                grad_norm=round(float(np.linalg.norm(res.jac)), 6),
            )
        )
        return th_opt[:d], th_opt[d : d + c_count], alphas_opt

    def fit(
        self,
        features: np.ndarray,
        categories: list[str],
        y_accepted: np.ndarray,
        y_tier: np.ndarray,
        y_top: np.ndarray,
        sample_weights: np.ndarray | None = None,
    ) -> list[OptimizerTraceEntry]:
        """Fit all three heads with logged L-BFGS-B updates and return trace."""
        n, d = features.shape
        if n == 0:
            raise ValueError("Cannot fit OrdinalHierarchicalRanker on empty data")
        rng = np.random.default_rng(self.seed)
        self.trace = []

        self.categories = sorted(set(categories))
        self.cat_to_idx = {c: i for i, c in enumerate(self.categories)}
        cat_idx = np.array([self.cat_to_idx[c] for c in categories], dtype=np.int64)

        self.feat_mean = np.mean(features, axis=0)
        std = np.std(features, axis=0)
        std[std < 1e-6] = 1.0
        self.feat_std = std
        xs = self._standardize(features)

        sw = sample_weights if sample_weights is not None else np.ones(n, dtype=np.float64)
        sw = sw / max(1e-9, float(np.mean(sw)))

        self.w_acc, self.b_acc, self.u_acc = self._fit_binary_hierarchical(
            "acceptance", xs, cat_idx, y_accepted, sw, rng
        )

        acc_mask = y_accepted > 0.5
        xs_acc = xs[acc_mask]
        cat_acc = cat_idx[acc_mask]
        tier_acc = y_tier[acc_mask]
        top_acc = y_top[acc_mask]
        sw_acc = sw[acc_mask]

        self.w_ord, self.u_ord, self.thresholds = self._fit_ordinal_proportional_odds(
            xs_acc, cat_acc, tier_acc, sw_acc, rng
        )
        self.w_top, self.b_top, self.u_top = self._fit_binary_hierarchical(
            "top_editorial", xs_acc, cat_acc, top_acc, sw_acc, rng
        )
        self.laplace_acc = LaplacePosterior.fit_from_logistic(
            xs, self.w_acc, self.b_acc, l2_reg=self.l2_reg
        )
        self.laplace_top = LaplacePosterior.fit_from_logistic(
            xs_acc, self.w_top, self.b_top, l2_reg=self.l2_reg
        )
        self.is_fitted = True
        return list(self.trace)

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
            raise RuntimeError("OrdinalHierarchicalRanker must be fitted before predict()")

        xs = self._standardize(features)
        u_a = np.array([self.u_acc[self.cat_to_idx[c]] if c in self.cat_to_idx else 0.0 for c in categories])
        u_o = np.array([self.u_ord[self.cat_to_idx[c]] if c in self.cat_to_idx else 0.0 for c in categories])
        u_t = np.array([self.u_top[self.cat_to_idx[c]] if c in self.cat_to_idx else 0.0 for c in categories])

        p_acc = _sigmoid(xs @ self.w_acc + self.b_acc + u_a)
        eta_ord = xs @ self.w_ord + u_o
        cum = _sigmoid(self.thresholds[None, :] - eta_ord[:, None])
        p_tier = np.column_stack([
            cum[:, 0],
            np.maximum(1e-6, cum[:, 1] - cum[:, 0]),
            np.maximum(1e-6, cum[:, 2] - cum[:, 1]),
            np.maximum(1e-6, cum[:, 3] - cum[:, 2]),
            np.maximum(1e-6, 1.0 - cum[:, 3]),
        ])
        p_tier = p_tier / np.sum(p_tier, axis=1, keepdims=True)
        p_top = _sigmoid(xs @ self.w_top + self.b_top + u_t)

        if self.laplace_acc is not None and self.laplace_top is not None:
            p_acc_std = self.laplace_acc.predictive_prob_std(xs)
            p_top_std = self.laplace_top.predictive_prob_std(xs)
        else:
            dist_scale = np.clip(np.linalg.norm(xs, axis=1) / 8.0, 0.04, 0.25)
            p_acc_std = np.sqrt(np.clip(p_acc * (1.0 - p_acc), 0.005, 0.25)) * dist_scale
            p_top_std = np.sqrt(np.clip(p_top * (1.0 - p_top), 0.005, 0.25)) * dist_scale

        return ComponentPredictions(
            p_accepted=np.clip(p_acc, 0.005, 0.995),
            p_tier_given_accepted=p_tier,
            p_top_given_accepted=np.clip(p_top, 0.002, 0.98),
            p_accepted_std=p_acc_std,
            p_top_std=p_top_std,
        )

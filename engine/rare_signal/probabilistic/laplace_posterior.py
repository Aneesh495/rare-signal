"""Laplace Hessian posterior covariance for logistic acceptance and top-editorial heads."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np


def _sigmoid(z: np.ndarray) -> np.ndarray:
    return 1.0 / (1.0 + np.exp(-np.clip(z, -30.0, 30.0)))


@dataclass
class LaplacePosterior:
    """Gaussian Laplace approximation N(w_map, H^-1) around fitted logistic weights."""

    mean_weights: np.ndarray
    bias: float
    covariance: np.ndarray

    @classmethod
    def fit_from_logistic(
        cls,
        x_std: np.ndarray,
        weights: np.ndarray,
        bias: float,
        *,
        l2_reg: float = 3.0,
    ) -> LaplacePosterior:
        n, d = x_std.shape
        if n == 0 or d == 0:
            return cls(
                mean_weights=weights.copy(),
                bias=bias,
                covariance=np.eye(max(1, d), dtype=np.float64) * 0.05,
            )
        p = _sigmoid(x_std @ weights + bias)
        diag_w = np.clip(p * (1.0 - p), 1e-4, 0.25)
        hessian = (x_std.T * diag_w[None, :]) @ x_std + l2_reg * np.eye(d, dtype=np.float64)
        # Invert positive-definite Hessian safely
        cov = np.linalg.solve(hessian, np.eye(d, dtype=np.float64))
        return cls(mean_weights=weights.copy(), bias=bias, covariance=cov)

    def predictive_prob_std(self, x_std: np.ndarray) -> np.ndarray:
        """Compute delta-method predictive probability std from logit variance x^T Sigma x."""
        if x_std.shape[0] == 0:
            return np.zeros(0, dtype=np.float64)
        p = _sigmoid(x_std @ self.mean_weights + self.bias)
        # Row-wise quadratic form x_i^T Sigma x_i
        proj = x_std @ self.covariance
        logit_var = np.maximum(1e-6, np.sum(proj * x_std, axis=1))
        prob_std = p * (1.0 - p) * np.sqrt(logit_var)
        return np.clip(prob_std, 0.005, 0.35)

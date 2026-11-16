"""Laplace-approximated Bayesian Probit binary classifier with Newton-Raphson IRLS.

Computes closed-form Gaussian CDF predictive probabilities marginalized over the
Laplace posterior covariance matrix Sigma: P(y=1 | x) = Phi(mu / sqrt(1 + pi*sigma^2/8)).
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field

import numpy as np


def _norm_pdf(z: np.ndarray) -> np.ndarray:
    return np.exp(-0.5 * np.clip(z * z, 0.0, 100.0)) / math.sqrt(2.0 * math.pi)


def _norm_cdf(z: np.ndarray) -> np.ndarray:
    # Fast vectorized probit via numpy + math.erf
    zc = np.clip(z, -8.0, 8.0)
    return 0.5 * (1.0 + np.vectorize(math.erf)(zc / math.sqrt(2.0)))


@dataclass(frozen=True)
class ProbitFitDiagnostics:
    """Convergence metrics and Laplace posterior trace for Bayesian Probit fit."""

    iterations: int
    converged: bool
    log_marginal_approx: float
    mean_predictive_std: float


@dataclass
class BayesianProbitRanker:
    """Gaussian-prior Probit GLM fitted via damped Newton-Raphson."""

    prior_precision: float = 1.5
    max_iter: int = 25
    tol: float = 1e-5
    weights: np.ndarray = field(default_factory=lambda: np.zeros(0, dtype=np.float64))
    posterior_cov: np.ndarray = field(default_factory=lambda: np.zeros((0, 0), dtype=np.float64))
    bias: float = 0.0

    def fit(self, x: np.ndarray, y_binary: np.ndarray) -> ProbitFitDiagnostics:
        """Fit probit posterior mode and Hessian inverse covariance via Newton steps."""
        n, d = x.shape
        if n == 0 or d == 0:
            self.weights = np.zeros(d, dtype=np.float64)
            self.posterior_cov = np.eye(max(1, d + 1), dtype=np.float64)
            return ProbitFitDiagnostics(0, True, 0.0, 0.0)

        x_aug = np.hstack([x, np.ones((n, 1), dtype=np.float64)])
        dim = d + 1
        w = np.zeros(dim, dtype=np.float64)
        y_signed = np.where(y_binary > 0.5, 1.0, -1.0)
        prior_mat = self.prior_precision * np.eye(dim, dtype=np.float64)
        prior_mat[-1, -1] = 0.05  # weak prior on intercept

        converged = False
        iters = 0
        for it in range(1, self.max_iter + 1):
            iters = it
            eta = y_signed * (x_aug @ w)
            phi = np.maximum(_norm_cdf(eta), 1e-12)
            dens = _norm_pdf(eta)
            # First and second derivatives of -log Phi(y_i * eta_i)
            mills = dens / phi
            grad_ll = -y_signed * mills
            hess_diag = np.maximum(1e-6, mills * (mills + eta))

            grad = x_aug.T @ grad_ll + prior_mat @ w
            hess = (x_aug.T * hess_diag[None, :]) @ x_aug + prior_mat
            try:
                step = np.linalg.solve(hess, grad)
            except np.linalg.LinAlgError:
                step = np.linalg.lstsq(hess + 1e-4 * np.eye(dim), grad, rcond=None)[0]
            w_new = w - 0.85 * step
            if float(np.max(np.abs(w_new - w))) < self.tol:
                w = w_new
                converged = True
                break
            w = w_new

        eta_f = y_signed * (x_aug @ w)
        phi_f = np.maximum(_norm_cdf(eta_f), 1e-12)
        mills_f = _norm_pdf(eta_f) / phi_f
        hess_f_diag = np.maximum(1e-6, mills_f * (mills_f + eta_f))
        hess_f = (x_aug.T * hess_f_diag[None, :]) @ x_aug + prior_mat
        try:
            cov = np.linalg.inv(hess_f)
        except np.linalg.LinAlgError:
            cov = np.linalg.pinv(hess_f)

        self.weights = w[:-1].copy()
        self.bias = float(w[-1])
        self.posterior_cov = cov

        ll = float(np.sum(np.log(phi_f)) - 0.5 * float(w @ (prior_mat @ w)))
        sign, logdet = np.linalg.slogdet(hess_f)
        lml = ll - 0.5 * logdet if sign > 0 else ll
        pred_vars = np.sum((x_aug @ cov) * x_aug, axis=1)
        mean_std = float(np.mean(np.sqrt(np.maximum(0.0, pred_vars))))
        return ProbitFitDiagnostics(
            iterations=iters,
            converged=converged,
            log_marginal_approx=round(lml, 4),
            mean_predictive_std=round(mean_std, 5),
        )

    def predict_proba_with_std(self, x: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
        """Return Bayesian marginalized acceptance probabilities and latent stds."""
        if x.shape[0] == 0:
            return np.zeros(0, dtype=np.float64), np.zeros(0, dtype=np.float64)
        x_aug = np.hstack([x, np.ones((x.shape[0], 1), dtype=np.float64)])
        mu = x @ self.weights + self.bias
        var_lat = np.maximum(0.0, np.sum((x_aug @ self.posterior_cov) * x_aug, axis=1))
        # Exact Bayesian probit integral: Phi(mu / sqrt(1 + var_lat))
        probs = _norm_cdf(mu / np.sqrt(1.0 + var_lat))
        stds = np.sqrt(var_lat)
        return probs, stds

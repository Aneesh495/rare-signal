"""Baseline non-learned rankers: raw_frequency, popularity, valid_first, curated_heuristics."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np


@dataclass(frozen=True)
class ComponentPredictions:
    """Raw component predictions before policy combination."""

    p_accepted: np.ndarray          # shape (N,)
    p_tier_given_accepted: np.ndarray  # shape (N, 5)
    p_top_given_accepted: np.ndarray   # shape (N,)
    p_accepted_std: np.ndarray      # shape (N,)
    p_top_std: np.ndarray           # shape (N,)


def _softmax_rows(logits: np.ndarray) -> np.ndarray:
    shifted = logits - np.max(logits, axis=1, keepdims=True)
    ex = np.exp(shifted)
    return ex / np.sum(ex, axis=1, keepdims=True)


def _tier_probs_from_latent(latent_score: np.ndarray) -> np.ndarray:
    """Map scalar rarity latent score in [0, 1] into a smooth 5-tier ordinal distribution."""
    centers = np.array([0.12, 0.34, 0.56, 0.78, 0.94], dtype=np.float64)
    logits = -12.0 * (latent_score[:, None] - centers[None, :]) ** 2
    return _softmax_rows(logits)


class BaselineRanker:
    """Implements the four required non-learned baseline methods."""

    SUPPORTED_MODELS = (
        "raw_frequency",
        "popularity",
        "valid_first",
        "curated_heuristics",
    )

    def __init__(self, model_name: str) -> None:
        if model_name not in self.SUPPORTED_MODELS:
            raise ValueError(f"Unknown baseline model: {model_name}")
        self.model_name = model_name

    def predict(self, features: np.ndarray) -> ComponentPredictions:
        n = features.shape[0]
        if n == 0:
            return ComponentPredictions(
                p_accepted=np.zeros(0),
                p_tier_given_accepted=np.zeros((0, 5)),
                p_top_given_accepted=np.zeros(0),
                p_accepted_std=np.zeros(0),
                p_top_std=np.zeros(0),
            )

        det_score = features[:, 0]
        is_elig = features[:, 1]
        inv_zipf = features[:, 2]
        unfam = features[:, 3]
        sweet_spot = features[:, 4]
        mem = features[:, 5]
        ortho = features[:, 8]

        if self.model_name == "raw_frequency":
            # Naive inverse-frequency ranker: treats lowest corpus frequency as best regardless of taste
            p_acc = np.clip(0.35 + 0.55 * is_elig, 0.05, 0.96)
            latent = np.clip(inv_zipf, 0.02, 0.98)
            p_top = np.clip(0.10 + 0.75 * (inv_zipf ** 1.6), 0.02, 0.92)
        elif self.model_name == "popularity":
            # Inverse familiarity baseline
            p_acc = np.clip(0.35 + 0.55 * is_elig, 0.05, 0.96)
            latent = np.clip(unfam, 0.02, 0.98)
            p_top = np.clip(0.10 + 0.75 * (unfam ** 1.5), 0.02, 0.92)
        elif self.model_name == "valid_first":
            # Maximizes deterministic validity first, favoring familiar safe answers
            p_acc = np.clip(0.08 + 0.88 * det_score * is_elig, 0.03, 0.98)
            latent = np.clip(0.45 * (1.0 - unfam) + 0.35 * inv_zipf + 0.20 * mem, 0.05, 0.95)
            p_top = np.clip(0.12 + 0.30 * mem + 0.15 * det_score, 0.03, 0.70)
        else:
            # curated_heuristics: combines eligibility, sweet-spot band, memorability, and orthography
            p_acc = np.clip(0.06 + 0.89 * det_score * is_elig, 0.02, 0.98)
            latent = np.clip(0.40 * unfam + 0.35 * mem + 0.15 * sweet_spot + 0.10 * ortho, 0.05, 0.98)
            p_top = np.clip(0.05 + 0.48 * mem + 0.32 * sweet_spot + 0.10 * inv_zipf, 0.02, 0.92)

        p_tier = _tier_probs_from_latent(latent)
        p_acc_std = np.full(n, 0.12, dtype=np.float64)
        p_top_std = np.full(n, 0.15, dtype=np.float64)
        return ComponentPredictions(
            p_accepted=p_acc,
            p_tier_given_accepted=p_tier,
            p_top_given_accepted=p_top,
            p_accepted_std=p_acc_std,
            p_top_std=p_top_std,
        )

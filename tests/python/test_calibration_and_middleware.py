"""Tests for calibration Murphy decomposition, selective risk-coverage, and API middleware."""

from __future__ import annotations

import numpy as np

from rare_signal.api.middleware import ApiTelemetryCollector, TokenBucketLimiter
from rare_signal.api.routes import AppRuntime, dispatch_api_request
from rare_signal.config import EngineConfig
from rare_signal.corpus.knowledge_base import KnowledgeBase
from rare_signal.corpus.pack_builder import build_annotated_prompt_pack
from rare_signal.eval import CalibrationAblationRunner, decompose_brier


def test_calibration_ablation_and_brier_identity() -> None:
    rng = np.random.default_rng(7)
    probs = rng.uniform(0.1, 0.9, size=120)
    labels = (rng.uniform(0.0, 1.0, size=120) < probs).astype(np.float64)
    decomp = decompose_brier(probs, labels, n_bins=8)
    # Murphy decomposition approximation: Brier ≈ Reliability - Resolution + Uncertainty
    approx = decomp.reliability - decomp.resolution + decomp.uncertainty
    assert abs(decomp.brier_score - approx) < 0.03
    assert 0.0 <= decomp.ece <= decomp.mce <= 1.0

    runner = CalibrationAblationRunner()
    tier_probs = np.tile(np.array([[0.15, 0.2, 0.25, 0.2, 0.2]]), (120, 1))
    tier_idx = rng.integers(0, 5, size=120)
    abl = runner.analyze_model(
        "calibrated_joint",
        p_accepted=probs,
        y_accepted=labels,
        p_top_given_accepted=probs,
        y_top_given_accepted=labels,
        p_tier_given_accepted=tier_probs,
        y_tier_zero_indexed=tier_idx,
        seed=101,
    )
    assert abl.brier_ci_lower <= abl.acceptance_brier.brier_score <= abl.brier_ci_upper
    assert len(abl.risk_coverage_curve) == 6
    assert abl.risk_coverage_curve[0].coverage >= abl.risk_coverage_curve[-1].coverage


def test_middleware_and_extended_api_routes(tmp_path) -> None:
    limiter = TokenBucketLimiter(capacity=3.0, refill_per_sec=0.0)
    assert limiter.allow("client_a")
    assert limiter.allow("client_a")
    assert limiter.allow("client_a")
    assert not limiter.allow("client_a")

    telemetry = ApiTelemetryCollector()
    telemetry.record("GET /api/health", 200, 4.2)
    telemetry.record("POST /api/recommend", 400, 1.5)
    snap = telemetry.snapshot()
    assert len(snap) == 2

    kb = KnowledgeBase.build_curated()
    prompts = build_annotated_prompt_pack(kb)
    cfg = EngineConfig(repo_root=tmp_path, profile="fast")
    rt = AppRuntime(kb, prompts, cfg)

    st, dis = dispatch_api_request(rt, "GET", "/api/retrieval/disambiguate", {"surface": ["Quetzal"]}, None)
    assert st == 200
    assert dis["disambiguation"]["is_ambiguous"] is True

    st_t, tel = dispatch_api_request(rt, "GET", "/api/diagnostics/telemetry", {}, None)
    assert st_t == 200
    assert len(tel["routes"]) >= 1

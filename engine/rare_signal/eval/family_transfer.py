"""Cross-family transfer evaluation and paired bootstrap significance testing."""

from __future__ import annotations

from dataclasses import asdict, dataclass

import numpy as np

from rare_signal.config import ScoringRules
from rare_signal.eval.metrics import ModelEvaluationSummary, score_policy_responses
from rare_signal.models_types import ObjectiveMode, PolicyRequest, PromptInstance
from rare_signal.policy.timed_policy import RareSignalPolicyEngine


@dataclass(frozen=True)
class PairedBootstrapResult:
    """Paired bootstrap comparison of model A minus model B realized points."""

    model_a: str
    model_b: str
    mean_diff_points: float
    ci_95_low: float
    ci_95_high: float
    p_value_one_sided: float
    n_prompts: int

    def to_dict(self) -> dict[str, object]:
        return asdict(self)


@dataclass(frozen=True)
class FamilyTransferReport:
    """Breakdown across standard English, multilingual, and ambiguous prompt families."""

    standard_en: ModelEvaluationSummary
    multilingual_challenge: ModelEvaluationSummary
    ambiguous_challenge: ModelEvaluationSummary
    bootstrap_vs_popularity: PairedBootstrapResult

    def to_dict(self) -> dict[str, object]:
        return {
            "standard_en": asdict(self.standard_en),
            "multilingual_challenge": asdict(self.multilingual_challenge),
            "ambiguous_challenge": asdict(self.ambiguous_challenge),
            "bootstrap_vs_popularity": self.bootstrap_vs_popularity.to_dict(),
        }


def paired_bootstrap_score_diff(
    scores_a: list[float],
    scores_b: list[float],
    *,
    model_a: str,
    model_b: str,
    n_resamples: int = 500,
    seed: int = 101,
) -> PairedBootstrapResult:
    """Compute paired bootstrap confidence interval and one-sided p-value."""
    n = min(len(scores_a), len(scores_b))
    if n == 0:
        return PairedBootstrapResult(model_a, model_b, 0.0, 0.0, 0.0, 1.0, 0)
    diffs = np.array(scores_a[:n], dtype=np.float64) - np.array(scores_b[:n], dtype=np.float64)
    rng = np.random.default_rng(seed)
    boot_means = np.empty(n_resamples, dtype=np.float64)
    for b in range(n_resamples):
        idx = rng.integers(0, n, size=n)
        boot_means[b] = float(np.mean(diffs[idx]))

    p_val = float(np.mean(boot_means <= 0.0))
    return PairedBootstrapResult(
        model_a=model_a,
        model_b=model_b,
        mean_diff_points=round(float(np.mean(diffs)), 3),
        ci_95_low=round(float(np.percentile(boot_means, 2.5)), 3),
        ci_95_high=round(float(np.percentile(boot_means, 97.5)), 3),
        p_value_one_sided=round(p_val, 4),
        n_prompts=n,
    )


def evaluate_family_transfer(
    engine: RareSignalPolicyEngine,
    prompts: list[PromptInstance],
    rules: ScoringRules,
    *,
    seed: int = 101,
) -> FamilyTransferReport:
    """Compare calibrated_joint transfer across English, multilingual, and ambiguous subsets."""
    std_p = [p for p in prompts if not p.is_multilingual_challenge and not p.is_ambiguous and not p.has_zero_valid_answers]
    multi_p = [p for p in prompts if p.is_multilingual_challenge]
    amb_p = [p for p in prompts if p.is_ambiguous]

    def run_set(sub: list[PromptInstance], model: str) -> tuple[ModelEvaluationSummary, list[float]]:
        resps = [
            engine.recommend(
                PolicyRequest(
                    prompt_text=p.prompt_text,
                    objective=ObjectiveMode.EXPECTED_POINTS,
                    model_name=model,
                    seed=seed,
                )
            )
            for p in sub
        ]
        pts: list[float] = []
        for pr, rp in zip(sub, resps):
            if rp.recommended_answer and rp.recommended_answer.canonical_id in pr.expected_answer_ids:
                t = pr.tier_assignments.get(rp.recommended_answer.canonical_id, 3)
                pts.append(float(rules.tier_points[t - 1]))
            else:
                pts.append(0.0)
        return score_policy_responses(model, sub, resps, rules), pts

    std_sum, std_pts = run_set(std_p[:60], "calibrated_joint")
    _, pop_pts = run_set(std_p[:60], "popularity")
    multi_sum, _ = run_set(multi_p[:30], "calibrated_joint")
    amb_sum, _ = run_set(amb_p[:30], "calibrated_joint")

    boot = paired_bootstrap_score_diff(
        std_pts, pop_pts, model_a="calibrated_joint", model_b="popularity", seed=seed
    )
    return FamilyTransferReport(
        standard_en=std_sum,
        multilingual_challenge=multi_sum,
        ambiguous_challenge=amb_sum,
        bootstrap_vs_popularity=boot,
    )

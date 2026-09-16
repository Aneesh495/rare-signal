"""3-seed rarity model evaluation, baseline comparison, topic holdouts, and transfer checks."""

from __future__ import annotations

from dataclasses import asdict, dataclass

import numpy as np

from rare_signal.config import EngineConfig
from rare_signal.corpus.knowledge_base import KnowledgeBase
from rare_signal.eval.leakage import LeakageAuditReport, audit_split_leakage
from rare_signal.eval.metrics import ModelEvaluationSummary, score_policy_responses
from rare_signal.eval.miss_analysis import PopularityMissCase, extract_popularity_miss_cases
from rare_signal.eval.splits import build_topic_holdout_split, partition_by_split
from rare_signal.models_types import ObjectiveMode, PolicyRequest, PromptInstance
from rare_signal.policy.timed_policy import RareSignalPolicyEngine
from rare_signal.probabilistic.agreement import (
    AnnotatorAgreementReport,
    compute_annotator_agreement,
)
from rare_signal.probabilistic.training import TrainedModelSuite, fit_model_suite_for_seed

ALL_MODEL_NAMES: tuple[str, ...] = (
    "raw_frequency",
    "popularity",
    "valid_first",
    "curated_heuristics",
    "eb_hierarchical",
    "ordinal_hierarchical",
    "calibrated_joint",
)


@dataclass(frozen=True)
class SeedAggregateMetric:
    """Mean and standard deviation across the 3 training seeds for a learned model."""

    model_name: str
    seeds: tuple[int, ...]
    realized_score_mean: float
    realized_score_std: float
    top_recall_at_3_mean: float
    top_recall_at_3_std: float
    acceptance_ece_mean: float
    ordinal_rps_mean: float


@dataclass(frozen=True)
class RarityEvaluationReport:
    """Complete multi-seed rarity evaluation report including holdouts and miss cases."""

    profile: str
    seeds: tuple[int, ...]
    leakage_audit: LeakageAuditReport
    annotator_agreement: AnnotatorAgreementReport
    model_summaries: dict[str, ModelEvaluationSummary]
    multi_seed_aggregates: dict[str, SeedAggregateMetric]
    topic_holdout_categories: tuple[str, ...]
    topic_holdout_summaries: dict[str, ModelEvaluationSummary]
    miss_cases: tuple[PopularityMissCase, ...]
    prespecified_gate_passed: bool
    gate_notes: tuple[str, ...]
    optimizer_traces_sample: dict[int, list[dict[str, object]]]

    def to_dict(self) -> dict[str, object]:
        return {
            "profile": self.profile,
            "seeds": list(self.seeds),
            "leakage_audit": asdict(self.leakage_audit),
            "annotator_agreement": asdict(self.annotator_agreement),
            "model_summaries": {k: asdict(v) for k, v in self.model_summaries.items()},
            "multi_seed_aggregates": {
                k: asdict(v) for k, v in self.multi_seed_aggregates.items()
            },
            "topic_holdout_categories": list(self.topic_holdout_categories),
            "topic_holdout_summaries": {
                k: asdict(v) for k, v in self.topic_holdout_summaries.items()
            },
            "miss_cases": [m.to_dict() for m in self.miss_cases],
            "prespecified_gate_passed": self.prespecified_gate_passed,
            "gate_notes": list(self.gate_notes),
            "optimizer_traces_sample": self.optimizer_traces_sample,
        }


def run_rarity_evaluation(
    kb: KnowledgeBase,
    prompts: list[PromptInstance],
    config: EngineConfig,
    *,
    eval_limit: int | None = None,
) -> tuple[RarityEvaluationReport, dict[int, TrainedModelSuite]]:
    """Train 3-seed suites, audit leakage, evaluate all baselines/learned models and topic holdouts."""
    parts = partition_by_split(prompts)
    leak_audit = audit_split_leakage(parts.train + parts.val, parts.test + parts.untouched_holdout)
    if not leak_audit.passed:
        raise RuntimeError(f"Split leakage detected: {leak_audit}")

    # Evaluate on frozen untouched_holdout + test (bounded in fast profile for speed)
    eval_prompts = parts.untouched_holdout + parts.test
    if eval_limit is not None:
        # Ensure zero-valid prompts are preserved in eval sample
        zero_p = [p for p in eval_prompts if p.has_zero_valid_answers]
        non_zero_p = [p for p in eval_prompts if not p.has_zero_valid_answers]
        eval_prompts = non_zero_p[: max(20, eval_limit - len(zero_p))] + zero_p

    seeds = config.training_seeds
    suites: dict[int, TrainedModelSuite] = {}
    traces_sample: dict[int, list[dict[str, object]]] = {}
    for s in seeds:
        suite = fit_model_suite_for_seed(kb, parts.train, parts.val, seed=s)
        suites[s] = suite
        traces_sample[s] = [asdict(t) for t in suite.optimizer_trace[:12]]

    engine = RareSignalPolicyEngine(kb, config, suites_by_seed=suites)

    # Evaluate baselines + learned models (primary seed 101 for single-table summary)
    model_summaries: dict[str, ModelEvaluationSummary] = {}
    pop_responses = []
    for m_name in ALL_MODEL_NAMES:
        resps = [
            engine.recommend(
                PolicyRequest(
                    prompt_text=p.prompt_text,
                    objective=ObjectiveMode.EXPECTED_POINTS,
                    model_name=m_name,
                    seed=seeds[0],
                    min_p_accepted=0.38,
                )
            )
            for p in eval_prompts
        ]
        if m_name == "popularity":
            pop_responses = resps
        model_summaries[m_name] = score_policy_responses(
            m_name, eval_prompts, resps, config.scoring
        )

    # Multi-seed variance evaluation for learned models
    aggregates: dict[str, SeedAggregateMetric] = {}
    for m_name in ("eb_hierarchical", "ordinal_hierarchical", "calibrated_joint"):
        r_scores: list[float] = []
        r_top3: list[float] = []
        r_ece: list[float] = []
        r_rps: list[float] = []
        for s in seeds:
            resps = [
                engine.recommend(
                    PolicyRequest(
                        prompt_text=p.prompt_text,
                        objective=ObjectiveMode.EXPECTED_POINTS,
                        model_name=m_name,
                        seed=s,
                        min_p_accepted=0.38,
                    )
                )
                for p in eval_prompts
            ]
            summ = score_policy_responses(m_name, eval_prompts, resps, config.scoring)
            r_scores.append(summ.mean_realized_score)
            r_top3.append(summ.top_recall_at_3)
            r_ece.append(summ.acceptance_ece)
            r_rps.append(summ.ordinal_rps)

        aggregates[m_name] = SeedAggregateMetric(
            model_name=m_name,
            seeds=seeds,
            realized_score_mean=round(float(np.mean(r_scores)), 2),
            realized_score_std=round(float(np.std(r_scores)), 3),
            top_recall_at_3_mean=round(float(np.mean(r_top3)), 4),
            top_recall_at_3_std=round(float(np.std(r_top3)), 4),
            acceptance_ece_mean=round(float(np.mean(r_ece)), 4),
            ordinal_rps_mean=round(float(np.mean(r_rps)), 4),
        )

    # Zero-shot topic holdout test (hold out Astronomy & Space + Food & Culinary)
    held_cats = ("Astronomy & Space", "Food & Culinary")
    topic_train, topic_test = build_topic_holdout_split(prompts, held_cats)
    topic_train_split = [p for p in topic_train if p.split == "train"]
    topic_val_split = [p for p in topic_train if p.split == "val"]
    topic_suite = fit_model_suite_for_seed(kb, topic_train_split, topic_val_split, seed=seeds[0])
    topic_engine = RareSignalPolicyEngine(kb, config, suites_by_seed={seeds[0]: topic_suite})
    topic_eval_subset = topic_test[:40]
    topic_summaries: dict[str, ModelEvaluationSummary] = {}
    for m_name in ("popularity", "curated_heuristics", "calibrated_joint"):
        t_resps = [
            topic_engine.recommend(
                PolicyRequest(
                    prompt_text=p.prompt_text,
                    objective=ObjectiveMode.EXPECTED_POINTS,
                    model_name=m_name,
                    seed=seeds[0],
                    min_p_accepted=0.38,
                )
            )
            for p in topic_eval_subset
        ]
        topic_summaries[m_name] = score_policy_responses(
            m_name, topic_eval_subset, t_resps, config.scoring
        )

    miss_cases = extract_popularity_miss_cases(kb, eval_prompts, pop_responses, limit=20)
    agreement = compute_annotator_agreement(prompts)

    joint_s = model_summaries["calibrated_joint"]
    raw_s = model_summaries["raw_frequency"]
    pop_s = model_summaries["popularity"]

    notes: list[str] = []
    gate_ok = True
    if joint_s.mean_realized_score <= raw_s.mean_realized_score:
        gate_ok = False
        notes.append(
            f"calibrated_joint realized score ({joint_s.mean_realized_score}) did not exceed raw_frequency ({raw_s.mean_realized_score})"
        )
    if joint_s.mean_realized_score <= pop_s.mean_realized_score:
        gate_ok = False
        notes.append(
            f"calibrated_joint realized score ({joint_s.mean_realized_score}) did not exceed popularity ({pop_s.mean_realized_score})"
        )
    if joint_s.top_recall_at_3 < pop_s.top_recall_at_3:
        gate_ok = False
        notes.append(
            f"calibrated_joint top_recall@3 ({joint_s.top_recall_at_3}) trailed popularity ({pop_s.top_recall_at_3})"
        )
    if not miss_cases:
        gate_ok = False
        notes.append("No popularity miss cases surfaced")
    if gate_ok:
        notes.append(
            f"Prespecified improvement satisfied: calibrated_joint={joint_s.mean_realized_score} pts "
            f"(top@3={joint_s.top_recall_at_3:.3f}, ECE={joint_s.acceptance_ece:.3f}) vs "
            f"popularity={pop_s.mean_realized_score} pts (top@3={pop_s.top_recall_at_3:.3f}, ECE={pop_s.acceptance_ece:.3f})"
        )

    report = RarityEvaluationReport(
        profile=config.profile,
        seeds=seeds,
        leakage_audit=leak_audit,
        annotator_agreement=agreement,
        model_summaries=model_summaries,
        multi_seed_aggregates=aggregates,
        topic_holdout_categories=held_cats,
        topic_holdout_summaries=topic_summaries,
        miss_cases=tuple(miss_cases),
        prespecified_gate_passed=gate_ok,
        gate_notes=tuple(notes),
        optimizer_traces_sample=traces_sample,
    )
    return report, suites

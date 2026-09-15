"""Multi-seed training orchestrator building training tables from grouped prompt splits."""

from __future__ import annotations

from dataclasses import dataclass
import hashlib
import json

import numpy as np

from rare_signal.corpus.knowledge_base import KnowledgeBase
from rare_signal.eligibility.evaluator import EligibilityEvaluator, EligibilityVerdict
from rare_signal.models_types import CanonicalEntity, PromptInstance
from rare_signal.probabilistic.baselines import BaselineRanker
from rare_signal.probabilistic.editorial_model import CalibratedJointRanker
from rare_signal.probabilistic.empirical_bayes import EmpiricalBayesRanker
from rare_signal.probabilistic.features import extract_candidate_features
from rare_signal.probabilistic.ordinal_model import OptimizerTraceEntry, OrdinalHierarchicalRanker
from rare_signal.probabilistic.selection_bias import SelectionBiasCorrector, SelectionBiasReport


@dataclass
class SplitDataset:
    """Prepared tabular dataset for one split with full entity/prompt back-references."""

    features: np.ndarray
    categories: list[str]
    y_accepted: np.ndarray
    y_tier: np.ndarray
    y_top: np.ndarray
    cohort_counts: np.ndarray
    volunteered_counts: np.ndarray


@dataclass
class TrainedModelSuite:
    """Collection of fitted learned models for a single seed plus diagnostics."""

    seed: int
    eb_ranker: EmpiricalBayesRanker
    ordinal_ranker: OrdinalHierarchicalRanker
    joint_ranker: CalibratedJointRanker
    selection_bias_report: SelectionBiasReport
    optimizer_trace: list[OptimizerTraceEntry]
    model_digest: str


def build_split_dataset(
    kb: KnowledgeBase,
    prompts: list[PromptInstance],
    *,
    max_negatives_per_prompt: int = 4,
    seed: int = 101,
) -> SplitDataset:
    """Construct positive + hard-negative candidate rows strictly from the given prompts."""
    rng = np.random.default_rng(seed)
    evaluator = EligibilityEvaluator(kb.normalizer)
    collision_surfaces = {r.normalized_surface for r in kb.collision_index.all_collisions()}

    feat_rows: list[np.ndarray] = []
    cats: list[str] = []
    y_acc: list[float] = []
    y_tier: list[int] = []
    y_top: list[float] = []
    coh: list[float] = []
    vol: list[float] = []

    for p in prompts:
        if p.has_zero_valid_answers or not p.expected_answer_ids:
            continue
        pos_ids = set(p.expected_answer_ids)
        pool_size = len(pos_ids)

        # Positive candidates
        for cid in p.expected_answer_ids:
            ent = kb.by_id.get(cid)
            if ent is None:
                continue
            verdict: EligibilityVerdict = evaluator.evaluate(ent, p.dsl_spec)
            feat = extract_candidate_features(
                ent,
                p.dsl_spec,
                verdict,
                pool_size=pool_size,
                is_collision=(ent.normalized_name in collision_surfaces),
                cohort_count=p.cohort_response_counts.get(cid, 0),
                volunteered_count=p.volunteered_attempt_counts.get(cid, 0),
            )
            feat_rows.append(feat)
            cats.append(p.category)
            # Majority vote across annotators for acceptance
            anns = p.annotator_judgments.get(cid, ())
            acc_flag = 1.0 if (not anns or sum(1 for a in anns if a.accepted) >= len(anns) / 2.0) else 0.0
            y_acc.append(acc_flag)
            tier_val = p.tier_assignments.get(cid, 3) - 1
            y_tier.append(max(0, min(4, tier_val)))
            y_top.append(1.0 if cid in p.top_editorial_ids else 0.0)
            coh.append(float(p.cohort_response_counts.get(cid, 1)))
            vol.append(float(p.volunteered_attempt_counts.get(cid, 1)))

        # Hard negatives from same category/type to train acceptance boundary honestly
        type_pool: list[CanonicalEntity] = []
        for req_t in p.dsl_spec.type_constraints:
            type_pool.extend(kb.by_type.get(req_t, ()))
        if not type_pool:
            type_pool = kb.by_category.get(p.category, kb.entities)
        neg_candidates = [e for e in type_pool if e.canonical_id not in pos_ids]
        if neg_candidates:
            pick_n = min(max_negatives_per_prompt, len(neg_candidates))
            chosen_idx = rng.choice(len(neg_candidates), size=pick_n, replace=False)
            for idx in chosen_idx:
                ent = neg_candidates[int(idx)]
                verdict = evaluator.evaluate(ent, p.dsl_spec)
                feat = extract_candidate_features(
                    ent,
                    p.dsl_spec,
                    verdict,
                    pool_size=pool_size,
                    is_collision=(ent.normalized_name in collision_surfaces),
                )
                feat_rows.append(feat)
                cats.append(p.category)
                y_acc.append(0.0)
                y_tier.append(0)
                y_top.append(0.0)
                coh.append(1.0)
                vol.append(2.0)

    if not feat_rows:
        return SplitDataset(
            features=np.zeros((0, 14), dtype=np.float64),
            categories=[],
            y_accepted=np.zeros(0),
            y_tier=np.zeros(0, dtype=np.int64),
            y_top=np.zeros(0),
            cohort_counts=np.zeros(0),
            volunteered_counts=np.zeros(0),
        )

    return SplitDataset(
        features=np.vstack(feat_rows),
        categories=cats,
        y_accepted=np.array(y_acc, dtype=np.float64),
        y_tier=np.array(y_tier, dtype=np.int64),
        y_top=np.array(y_top, dtype=np.float64),
        cohort_counts=np.array(coh, dtype=np.float64),
        volunteered_counts=np.array(vol, dtype=np.float64),
    )


def fit_model_suite_for_seed(
    kb: KnowledgeBase,
    train_prompts: list[PromptInstance],
    val_prompts: list[PromptInstance],
    *,
    seed: int = 101,
) -> TrainedModelSuite:
    """Fit EmpiricalBayes, OrdinalHierarchical, and CalibratedJoint models for one seed."""
    train_ds = build_split_dataset(kb, train_prompts, seed=seed)
    val_ds = build_split_dataset(kb, val_prompts, seed=seed + 17)

    sb = SelectionBiasCorrector()
    ipw_weights, sb_report = sb.fit_and_compute_weights(
        train_ds.features, train_ds.cohort_counts, train_ds.volunteered_counts
    )

    eb = EmpiricalBayesRanker(seed=seed)
    eb.fit(
        train_ds.features,
        train_ds.categories,
        train_ds.y_accepted,
        train_ds.y_tier,
        train_ds.y_top,
        sample_weights=ipw_weights,
    )

    ord_model = OrdinalHierarchicalRanker(seed=seed)
    ord_model.fit(
        train_ds.features,
        train_ds.categories,
        train_ds.y_accepted,
        train_ds.y_tier,
        train_ds.y_top,
        sample_weights=ipw_weights,
    )

    joint = CalibratedJointRanker(seed=seed)
    joint_trace = joint.fit(
        train_ds.features,
        train_ds.categories,
        train_ds.y_accepted,
        train_ds.y_tier,
        train_ds.y_top,
        ipw_weights,
        val_ds.features,
        val_ds.categories,
        val_ds.y_accepted,
        val_ds.y_top,
    )

    digest_payload = json.dumps(
        {
            "seed": seed,
            "w_acc": [round(float(x), 6) for x in joint.ordinal.w_acc],
            "w_ord": [round(float(x), 6) for x in joint.ordinal.w_ord],
            "w_top": [round(float(x), 6) for x in joint.ordinal.w_top],
            "thresholds": [round(float(x), 6) for x in joint.ordinal.thresholds],
        },
        sort_keys=True,
    ).encode("utf-8")

    return TrainedModelSuite(
        seed=seed,
        eb_ranker=eb,
        ordinal_ranker=ord_model,
        joint_ranker=joint,
        selection_bias_report=sb_report,
        optimizer_trace=joint_trace,
        model_digest=hashlib.sha256(digest_payload).hexdigest()[:16],
    )


def get_baseline_ranker(model_name: str) -> BaselineRanker:
    return BaselineRanker(model_name)

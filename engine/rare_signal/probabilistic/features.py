"""Feature extraction for acceptance, ordinal rarity tier, and editorial top-tier models."""

from __future__ import annotations

import math

import numpy as np

from rare_signal.corpus.lexical_priors import (
    compute_orthographic_rarity,
    compute_zipf_frequency,
    estimate_answer_availability,
)
from rare_signal.eligibility.evaluator import EligibilityVerdict
from rare_signal.models_types import CanonicalEntity, PromptInstance, QueryDSLSpec

FEATURE_NAMES: tuple[str, ...] = (
    "det_eligibility_score",
    "is_eligible",
    "inv_zipf_norm",
    "contextual_unfamiliarity",
    "sweet_spot_kernel",
    "editorial_memorability",
    "type_rarity",
    "answer_availability",
    "orthographic_rarity",
    "alias_count_log",
    "has_obsolete_alias",
    "is_alias_collision",
    "volunteered_cohort_log_ratio",
    "parse_confidence",
)


def extract_candidate_features(
    entity: CanonicalEntity,
    spec: QueryDSLSpec,
    verdict: EligibilityVerdict,
    *,
    pool_size: int = 25,
    is_collision: bool = False,
    cohort_count: int = 0,
    volunteered_count: int = 0,
) -> np.ndarray:
    """Compute the 14-dimensional feature vector for a (prompt, candidate) pair."""
    zipf = compute_zipf_frequency(entity.corpus_frequency_pmw)
    inv_zipf_norm = max(0.0, min(1.0, (6.0 - zipf) / 4.5))
    unfam = max(0.0, min(1.0, 1.0 - entity.contextual_familiarity))
    sweet_spot = math.exp(-((entity.contextual_familiarity - 0.24) ** 2) / (2.0 * 0.18**2))
    avail = estimate_answer_availability(entity, pool_size)
    ortho = compute_orthographic_rarity(entity.display_name)
    alias_log = min(1.0, math.log1p(len(entity.aliases)) / 2.5)
    has_obs = 1.0 if any(a.is_obsolete for a in entity.aliases) else 0.0
    coll = 1.0 if is_collision else 0.0

    if cohort_count > 0 or volunteered_count > 0:
        ratio = math.log((volunteered_count + 1.0) / (cohort_count + 1.0))
        ratio_norm = max(-1.0, min(1.0, ratio / 2.5))
    else:
        ratio_norm = 0.0

    return np.array(
        [
            float(verdict.deterministic_score),
            1.0 if verdict.is_eligible else 0.0,
            float(inv_zipf_norm),
            float(unfam),
            float(sweet_spot),
            float(entity.editorial_memorability),
            float(entity.type_rarity),
            float(avail),
            float(ortho),
            float(alias_log),
            float(has_obs),
            float(coll),
            float(ratio_norm),
            float(spec.parse_confidence),
        ],
        dtype=np.float64,
    )


def build_prompt_candidate_matrix(
    prompt: PromptInstance,
    entities: list[CanonicalEntity],
    verdicts: dict[str, EligibilityVerdict],
    collision_surfaces: set[str],
) -> np.ndarray:
    """Stack feature vectors for all candidate entities of a prompt."""
    pool_size = max(1, len(prompt.expected_answer_ids))
    rows = [
        extract_candidate_features(
            ent,
            prompt.dsl_spec,
            verdicts[ent.canonical_id],
            pool_size=pool_size,
            is_collision=(ent.normalized_name in collision_surfaces),
            cohort_count=prompt.cohort_response_counts.get(ent.canonical_id, 0),
            volunteered_count=prompt.volunteered_attempt_counts.get(ent.canonical_id, 0),
        )
        for ent in entities
    ]
    if not rows:
        return np.zeros((0, len(FEATURE_NAMES)), dtype=np.float64)
    return np.vstack(rows)

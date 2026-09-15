"""Inter-annotator disagreement metrics (Fleiss' kappa, ordinal alpha, judgment entropy)."""

from __future__ import annotations

from dataclasses import dataclass
import math

from rare_signal.models_types import PromptInstance


@dataclass(frozen=True)
class AnnotatorAgreementReport:
    """Summary of multi-annotator agreement across acceptance, tiers, and top-answer picks."""

    items_evaluated: int
    acceptance_exact_agreement: float
    acceptance_fleiss_kappa: float
    tier_within_one_agreement: float
    tier_krippendorff_alpha_ordinal: float
    top_editorial_agreement: float
    mean_tier_entropy: float


def compute_annotator_agreement(prompts: list[PromptInstance]) -> AnnotatorAgreementReport:
    """Evaluate inter-annotator agreement across all prompt-candidate annotations."""
    acc_matches = 0
    top_matches = 0
    tier_within_one = 0
    entropies: list[float] = []

    # Fleiss kappa counters for binary acceptance (categories: rejected=0, accepted=1)
    n_items = 0
    p_i_sum = 0.0
    total_cat_counts = [0, 0]

    # Ordinal Krippendorff alpha counters for accepted tiers 1..5
    obs_disagreement = 0.0
    obs_pairs = 0
    all_tiers: list[int] = []

    for p in prompts:
        for _, jlist in p.annotator_judgments.items():
            if len(jlist) < 2:
                continue
            n_items += 1
            k = len(jlist)
            acc_vals = [1 if j.accepted else 0 for j in jlist]
            if len(set(acc_vals)) == 1:
                acc_matches += 1
            c0 = acc_vals.count(0)
            c1 = acc_vals.count(1)
            total_cat_counts[0] += c0
            total_cat_counts[1] += c1
            p_i_sum += (c0 * (c0 - 1) + c1 * (c1 - 1)) / (k * (k - 1))

            top_vals = [1 if j.is_top_editorial else 0 for j in jlist]
            if len(set(top_vals)) == 1:
                top_matches += 1

            tiers = [j.tier for j in jlist if j.accepted and j.tier > 0]
            if len(tiers) >= 2:
                if max(tiers) - min(tiers) <= 1:
                    tier_within_one += 1
                # Judgment Shannon entropy over tiers
                counts: dict[int, int] = {}
                for t in tiers:
                    counts[t] = counts.get(t, 0) + 1
                ent = -sum((cnt / len(tiers)) * math.log2(cnt / len(tiers)) for cnt in counts.values())
                entropies.append(ent)

                for i in range(len(tiers)):
                    all_tiers.append(tiers[i])
                    for j_idx in range(i + 1, len(tiers)):
                        obs_disagreement += float((tiers[i] - tiers[j_idx]) ** 2)
                        obs_pairs += 1

    if n_items == 0:
        return AnnotatorAgreementReport(0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0)

    p_bar = p_i_sum / n_items
    total_ratings = total_cat_counts[0] + total_cat_counts[1]
    p_e = sum((c / total_ratings) ** 2 for c in total_cat_counts) if total_ratings > 0 else 0.5
    fleiss_k = (p_bar - p_e) / (1.0 - p_e) if p_e < 0.9999 else 1.0

    # Ordinal expected squared disagreement from empirical tier marginals
    exp_disagreement = 0.0
    if len(all_tiers) >= 2:
        mean_t = sum(all_tiers) / len(all_tiers)
        var_t = sum((t - mean_t) ** 2 for t in all_tiers) / len(all_tiers)
        exp_disagreement = 2.0 * var_t
    d_o = obs_disagreement / max(1, obs_pairs)
    alpha_ord = (1.0 - (d_o / exp_disagreement)) if exp_disagreement > 1e-8 else 1.0

    return AnnotatorAgreementReport(
        items_evaluated=n_items,
        acceptance_exact_agreement=round(acc_matches / n_items, 4),
        acceptance_fleiss_kappa=round(fleiss_k, 4),
        tier_within_one_agreement=round(tier_within_one / max(1, len(entropies)), 4),
        tier_krippendorff_alpha_ordinal=round(alpha_ord, 4),
        top_editorial_agreement=round(top_matches / n_items, 4),
        mean_tier_entropy=round(sum(entropies) / max(1, len(entropies)), 4),
    )

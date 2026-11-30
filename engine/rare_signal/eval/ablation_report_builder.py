"""Multi-seed feature and model ablation report builder."""

from __future__ import annotations

import statistics
from dataclasses import dataclass
from typing import Mapping, Sequence


@dataclass(frozen=True)
class AblationRunObservation:
    """Measured metric tuple from one model variant and random seed."""

    variant_name: str
    seed: int
    nll: float
    brier: float
    ece: float
    top_editorial_auc: float
    mean_tier_mae: float


@dataclass(frozen=True)
class AblationVariantSummary:
    """Aggregated distribution and paired deltas vs baseline for one ablation variant."""

    variant_name: str
    seed_count: int
    mean_nll: float
    std_nll: float
    mean_brier: float
    mean_ece: float
    mean_top_editorial_auc: float
    mean_tier_mae: float
    delta_nll_vs_baseline: float
    delta_brier_vs_baseline: float
    seed_win_count_nll: int
    seed_loss_count_nll: int


@dataclass(frozen=True)
class AblationStudyReport:
    """Full cross-variant ablation report sorted by mean validation NLL."""

    baseline_variant: str
    variants: tuple[AblationVariantSummary, ...]
    best_variant: str

    def to_markdown_table(self) -> str:
        lines = [
            "| Variant | Seeds | Mean NLL (+/- std) | Brier | ECE | Top-Ed AUC | Delta NLL | Wins/Losses |",
            "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |",
        ]
        for v in self.variants:
            lines.append(
                f"| `{v.variant_name}` | {v.seed_count} | {v.mean_nll:.4f} (+/- {v.std_nll:.4f}) "
                f"| {v.mean_brier:.4f} | {v.mean_ece:.4f} | {v.mean_top_editorial_auc:.4f} "
                f"| {v.delta_nll_vs_baseline:+.4f} | {v.seed_win_count_nll}/{v.seed_loss_count_nll} |"
            )
        return "\n".join(lines)


def build_ablation_report(
    observations: Sequence[AblationRunObservation],
    *,
    baseline_variant: str,
) -> AblationStudyReport:
    """Aggregate per-seed metrics into paired comparison summaries against a baseline variant."""
    grouped: dict[str, dict[int, AblationRunObservation]] = {}
    for obs in observations:
        grouped.setdefault(obs.variant_name, {})[obs.seed] = obs

    if not grouped:
        return AblationStudyReport(
            baseline_variant=baseline_variant,
            variants=(),
            best_variant=baseline_variant,
        )

    if baseline_variant not in grouped:
        baseline_variant = sorted(grouped.keys())[0]
    base_by_seed = grouped[baseline_variant]
    base_mean_nll = _mean([o.nll for o in base_by_seed.values()])
    base_mean_brier = _mean([o.brier for o in base_by_seed.values()])

    summaries: list[AblationVariantSummary] = []
    for variant_name, seed_map in grouped.items():
        obs_list = [seed_map[s] for s in sorted(seed_map.keys())]
        nlls = [o.nll for o in obs_list]
        briers = [o.brier for o in obs_list]
        eces = [o.ece for o in obs_list]
        aucs = [o.top_editorial_auc for o in obs_list]
        maes = [o.mean_tier_mae for o in obs_list]

        wins = 0
        losses = 0
        paired_diffs: list[float] = []
        for s, cur in seed_map.items():
            base_obs = base_by_seed.get(s)
            if base_obs is None:
                continue
            diff = cur.nll - base_obs.nll
            paired_diffs.append(diff)
            if diff < -1e-6:
                wins += 1
            elif diff > 1e-6:
                losses += 1

        mean_nll = _mean(nlls)
        mean_brier = _mean(briers)
        delta_nll = _mean(paired_diffs) if paired_diffs else (mean_nll - base_mean_nll)
        delta_brier = (
            _mean([seed_map[s].brier - base_by_seed[s].brier for s in seed_map if s in base_by_seed])
            if paired_diffs
            else (mean_brier - base_mean_brier)
        )

        summaries.append(
            AblationVariantSummary(
                variant_name=variant_name,
                seed_count=len(obs_list),
                mean_nll=round(mean_nll, 6),
                std_nll=round(_pstdev(nlls), 6),
                mean_brier=round(mean_brier, 6),
                mean_ece=round(_mean(eces), 6),
                mean_top_editorial_auc=round(_mean(aucs), 6),
                mean_tier_mae=round(_mean(maes), 6),
                delta_nll_vs_baseline=round(delta_nll, 6),
                delta_brier_vs_baseline=round(delta_brier, 6),
                seed_win_count_nll=wins,
                seed_loss_count_nll=losses,
            )
        )

    ordered = sorted(summaries, key=lambda v: (v.mean_nll, v.mean_brier, v.variant_name))
    return AblationStudyReport(
        baseline_variant=baseline_variant,
        variants=tuple(ordered),
        best_variant=ordered[0].variant_name,
    )


def _mean(values: Sequence[float]) -> float:
    return sum(values) / float(len(values)) if values else 0.0


def _pstdev(values: Sequence[float]) -> float:
    if len(values) <= 1:
        return 0.0
    return float(statistics.pstdev(values))

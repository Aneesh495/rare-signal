"""Markdown study report generator summarizing coverage, priors, uncertainty, and miss cases."""

from __future__ import annotations

from pathlib import Path

from rare_signal.corpus.lexical_priors import summarize_category_priors
from rare_signal.corpus.knowledge_base import KnowledgeBase
from rare_signal.corpus.validator import CorpusValidationReport
from rare_signal.eval.benchmark_retrieval import RetrievalBenchmarkReport
from rare_signal.eval.evaluate_rarity import RarityEvaluationReport


def write_study_report(
    out_path: Path,
    kb: KnowledgeBase,
    corpus_report: CorpusValidationReport,
    retrieval_report: RetrievalBenchmarkReport,
    rarity_report: RarityEvaluationReport,
) -> None:
    """Render detailed empirical study markdown from verified run metrics (zero em dashes)."""
    priors = summarize_category_priors(kb.entities)
    lines: list[str] = [
        "# Rare Signal Empirical Study: Coverage, Rarity Priors, Editorial Uncertainty, and Transfer",
        "",
        "## 1. Corpus Coverage and Split Isolation",
        f"- Total verified canonical entities: {corpus_report.entity_count}",
        f"- Total independently annotated prompt instances: {corpus_report.prompt_count}",
        f"- Distinct categories covered: {corpus_report.category_count} ({', '.join(corpus_report.categories)})",
        f"- Split distribution (grouped by paraphrase family): {corpus_report.split_counts}",
        f"- Cross-split paraphrase family leaks: {corpus_report.cross_split_family_leaks}",
        f"- Zero-valid-answer (unknown challenge) prompts: {corpus_report.zero_valid_prompt_count}",
        f"- Multilingual challenge prompts: {corpus_report.multilingual_prompt_count}",
        f"- Ambiguous multi-type challenge prompts: {corpus_report.ambiguous_prompt_count}",
        "",
        "## 2. Category Rarity Priors",
        "| Category | Entities | Mean Familiarity | Mean Zipf | Mean Editorial Memorability |",
        "|---|---:|---:|---:|---:|",
    ]
    for cat, stats in priors.items():
        lines.append(
            f"| {cat} | {int(stats['count'])} | {stats['mean_familiarity']:.3f} | "
            f"{stats['mean_zipf']:.3f} | {stats['mean_memorability']:.3f} |"
        )

    lines.extend([
        "",
        "## 3. Retrieval Benchmark Summary",
        f"- Prompts benchmarked: {retrieval_report.prompts_benchmarked}",
        f"- Recall@5: {retrieval_report.recall_at_5:.4f}",
        f"- Recall@20: {retrieval_report.recall_at_20:.4f}",
        f"- Mean Reciprocal Rank (MRR): {retrieval_report.mean_reciprocal_rank:.4f}",
        f"- Uncached latency p50 / p95: {retrieval_report.uncached_p50_ms:.2f} ms / {retrieval_report.uncached_p95_ms:.2f} ms",
        f"- Cached latency p50 / p95: {retrieval_report.cached_p50_ms:.3f} ms / {retrieval_report.cached_p95_ms:.3f} ms (speedup {retrieval_report.cache_speedup_ratio}x)",
        f"- Tight-budget (1 ms) anytime Recall@20: {retrieval_report.tight_budget_recall_at_20:.4f}",
        "",
        "## 4. Inter-Annotator Agreement and Editorial Uncertainty",
        f"- Evaluated prompt-candidate pairs: {rarity_report.annotator_agreement.items_evaluated}",
        f"- Acceptance exact agreement: {rarity_report.annotator_agreement.acceptance_exact_agreement:.4f}",
        f"- Acceptance Fleiss' kappa: {rarity_report.annotator_agreement.acceptance_fleiss_kappa:.4f}",
        f"- Tier within-1 agreement: {rarity_report.annotator_agreement.tier_within_one_agreement:.4f}",
        f"- Tier ordinal Krippendorff's alpha: {rarity_report.annotator_agreement.tier_krippendorff_alpha_ordinal:.4f}",
        f"- Mean tier judgment entropy: {rarity_report.annotator_agreement.mean_tier_entropy:.4f} bits",
        "",
        "## 5. Model Comparison on Untouched Holdout and Test Splits",
        "| Model | Mean Realized Pts | Mean Expected Pts | Validity Precision | Top Recall@1 | Top Recall@3 | Top Recall@5 | Acceptance ECE | Brier | Ordinal RPS | 90% CI Cov | Unknown Acc |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
    ])
    for m_name, s in rarity_report.model_summaries.items():
        lines.append(
            f"| {m_name} | {s.mean_realized_score:.2f} | {s.mean_expected_score:.2f} | "
            f"{s.validity_precision:.3f} | {s.top_recall_at_1:.3f} | {s.top_recall_at_3:.3f} | "
            f"{s.top_recall_at_5:.3f} | {s.acceptance_ece:.4f} | {s.acceptance_brier:.4f} | "
            f"{s.ordinal_rps:.4f} | {s.interval_coverage_90:.3f} | {s.unknown_prediction_accuracy:.3f} |"
        )

    lines.extend([
        "",
        "## 6. Three-Seed Stability (Seeds 101, 202, 303)",
        "| Learned Model | Realized Score (Mean +/- SD) | Top Recall@3 (Mean +/- SD) | Mean ECE | Mean Ordinal RPS |",
        "|---|---|---|---|---|",
    ])
    for m_name, agg in rarity_report.multi_seed_aggregates.items():
        lines.append(
            f"| {m_name} | {agg.realized_score_mean:.2f} +/- {agg.realized_score_std:.3f} | "
            f"{agg.top_recall_at_3_mean:.4f} +/- {agg.top_recall_at_3_std:.4f} | "
            f"{agg.acceptance_ece_mean:.4f} | {agg.ordinal_rps_mean:.4f} |"
        )

    lines.extend([
        "",
        f"## 7. Zero-Shot Topic Holdout Transfer ({', '.join(rarity_report.topic_holdout_categories)})",
        "| Model | Holdout Realized Pts | Holdout Validity Precision | Holdout Top Recall@3 | Holdout ECE |",
        "|---|---:|---:|---:|---:|",
    ])
    for m_name, s in rarity_report.topic_holdout_summaries.items():
        lines.append(
            f"| {m_name} | {s.mean_realized_score:.2f} | {s.validity_precision:.3f} | "
            f"{s.top_recall_at_3:.3f} | {s.acceptance_ece:.4f} |"
        )

    lines.extend([
        "",
        "## 8. Miss Cases Where Lower Estimated Popularity Did Not Yield Top Tier",
        "Naive inverse-frequency and inverse-popularity heuristics systematically misrank obscure low-memorability items above clever, curated Tier 5 answers:",
        "",
    ])
    for mc in rarity_report.miss_cases[:8]:
        lines.append(
            f"- **{mc.prompt_text}** ({mc.category}): Popularity picked `{mc.popularity_pick_name}` "
            f"(familiarity={mc.popularity_pick_familiarity:.2f}, memorability={mc.popularity_pick_memorability:.2f}, "
            f"Tier {mc.popularity_pick_realized_tier}) instead of top editorial `{mc.top_editorial_name}` "
            f"(familiarity={mc.top_editorial_familiarity:.2f}, memorability={mc.top_editorial_memorability:.2f})."
        )

    lines.extend([
        "",
        "## 9. Scope Boundary: Local Game vs External Observations",
        "- All scores above reflect the Rare Signal offline research benchmark and local rule family.",
        "- Official external `krillion.io` accuracy remains explicitly `unverified` whenever no representative external ground-truth sample is supplied.",
        "",
    ])

    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text("\n".join(lines), encoding="utf-8")

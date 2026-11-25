"""Evaluation splits, leakage auditing, retrieval benchmarks, and rarity study reports."""

from rare_signal.eval.benchmark_retrieval import RetrievalBenchmarkReport, run_retrieval_benchmark
from rare_signal.eval.bootstrap_paired_diff import PairedBootstrapResult, run_paired_bootstrap_test
from rare_signal.eval.adversarial_probes import (
    AdversarialProbeCase,
    AdversarialProbeReport,
    run_adversarial_probes,
)
from rare_signal.eval.calibration_study import (
    BrierDecomposition,
    CalibrationAblationRunner,
    ModelCalibrationAblation,
    RiskCoveragePoint,
    bootstrap_brier_interval,
    compute_risk_coverage_curve,
    decompose_brier,
)
from rare_signal.eval.counterfactual_policy_eval import (
    CounterfactualEvalSummary,
    LoggedActionSample,
    evaluate_doubly_robust,
)
from rare_signal.eval.evaluate_rarity import (
    ALL_MODEL_NAMES,
    RarityEvaluationReport,
    SeedAggregateMetric,
    run_rarity_evaluation,
)
from rare_signal.eval.family_diagnostics import (
    CategoryVarianceSummary,
    PoolBucketStats,
    analyze_category_family_variance,
    stratify_by_valid_pool_size,
)
from rare_signal.eval.leakage import LeakageAuditReport, audit_split_leakage
from rare_signal.eval.metrics import ModelEvaluationSummary, score_policy_responses
from rare_signal.eval.miss_analysis import PopularityMissCase, extract_popularity_miss_cases
from rare_signal.eval.seed_variance_report import SeedPairwiseStability, compute_seed_concordance
from rare_signal.eval.slice_robustness import SliceMetricRow, evaluate_robustness_slices
from rare_signal.eval.splits import (
    PartitionedPrompts,
    build_chronological_split,
    build_topic_holdout_split,
    partition_by_split,
)
from rare_signal.eval.study_report import write_study_report

__all__ = [
    "ALL_MODEL_NAMES",
    "AdversarialProbeCase",
    "AdversarialProbeReport",
    "BrierDecomposition",
    "CalibrationAblationRunner",
    "CategoryVarianceSummary",
    "CounterfactualEvalSummary",
    "LeakageAuditReport",
    "LoggedActionSample",
    "ModelCalibrationAblation",
    "ModelEvaluationSummary",
    "PairedBootstrapResult",
    "PartitionedPrompts",
    "PoolBucketStats",
    "PopularityMissCase",
    "RarityEvaluationReport",
    "RetrievalBenchmarkReport",
    "RiskCoveragePoint",
    "SeedAggregateMetric",
    "SeedPairwiseStability",
    "SliceMetricRow",
    "analyze_category_family_variance",
    "audit_split_leakage",
    "bootstrap_brier_interval",
    "build_chronological_split",
    "build_topic_holdout_split",
    "compute_risk_coverage_curve",
    "compute_seed_concordance",
    "decompose_brier",
    "evaluate_doubly_robust",
    "evaluate_robustness_slices",
    "extract_popularity_miss_cases",
    "partition_by_split",
    "run_adversarial_probes",
    "run_paired_bootstrap_test",
    "run_rarity_evaluation",
    "run_retrieval_benchmark",
    "score_policy_responses",
    "stratify_by_valid_pool_size",
    "write_study_report",
]

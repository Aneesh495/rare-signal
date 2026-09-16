"""Evaluation splits, leakage auditing, retrieval benchmarks, and rarity study reports."""

from rare_signal.eval.benchmark_retrieval import RetrievalBenchmarkReport, run_retrieval_benchmark
from rare_signal.eval.evaluate_rarity import (
    ALL_MODEL_NAMES,
    RarityEvaluationReport,
    SeedAggregateMetric,
    run_rarity_evaluation,
)
from rare_signal.eval.leakage import LeakageAuditReport, audit_split_leakage
from rare_signal.eval.metrics import ModelEvaluationSummary, score_policy_responses
from rare_signal.eval.miss_analysis import PopularityMissCase, extract_popularity_miss_cases
from rare_signal.eval.splits import (
    PartitionedPrompts,
    build_chronological_split,
    build_topic_holdout_split,
    partition_by_split,
)
from rare_signal.eval.study_report import write_study_report

__all__ = [
    "ALL_MODEL_NAMES",
    "LeakageAuditReport",
    "ModelEvaluationSummary",
    "PartitionedPrompts",
    "PopularityMissCase",
    "RarityEvaluationReport",
    "RetrievalBenchmarkReport",
    "SeedAggregateMetric",
    "audit_split_leakage",
    "build_chronological_split",
    "build_topic_holdout_split",
    "extract_popularity_miss_cases",
    "partition_by_split",
    "run_rarity_evaluation",
    "run_retrieval_benchmark",
    "score_policy_responses",
    "write_study_report",
]

"""Probabilistic ranking, Empirical Bayes, ordinal proportional odds, IPW, and calibration."""

from rare_signal.probabilistic.agreement import AnnotatorAgreementReport, compute_annotator_agreement
from rare_signal.probabilistic.baselines import BaselineRanker, ComponentPredictions
from rare_signal.probabilistic.bayesian_logistic_probit import (
    BayesianProbitRanker,
    ProbitFitDiagnostics,
)
from rare_signal.probabilistic.bootstrap_ensemble import (
    EnsembleUncertaintySummary,
    aggregate_seed_predictions,
    build_conformal_utility_band,
)
from rare_signal.probabilistic.calibration import (
    CalibrationMetrics,
    IsotonicCalibrator,
    PlattCalibrator,
    compute_ece_and_brier,
    compute_ordinal_rps,
)
from rare_signal.probabilistic.dirichlet_smoothing import (
    DirichletTierSmoother,
    SmoothedTierDistribution,
)
from rare_signal.probabilistic.editorial_model import CalibratedJointRanker
from rare_signal.probabilistic.editorial_taste_features import (
    EditorialTasteBreakdown,
    analyze_editorial_taste,
    rank_by_editorial_taste,
)
from rare_signal.probabilistic.empirical_bayes import CategoryPosterior, EmpiricalBayesRanker
from rare_signal.probabilistic.features import (
    FEATURE_NAMES,
    build_prompt_candidate_matrix,
    extract_candidate_features,
)
from rare_signal.probabilistic.gradient_boosting_calibrator import (
    DecisionStump,
    GradientBoostedResidualCalibrator,
)
from rare_signal.probabilistic.hierarchical_shrinkage_em import (
    HierarchicalVarianceEstimate,
    fit_hierarchical_em,
)
from rare_signal.probabilistic.mondrian_conformal import (
    CategoryConformalCalibration,
    ConformalTierSet,
    MondrianConformalTierPredictor,
)
from rare_signal.probabilistic.ordinal_calibration_diagnostics import (
    OrdinalCalibrationDiagnostics,
    compute_ordinal_diagnostics,
)
from rare_signal.probabilistic.ordinal_model import OptimizerTraceEntry, OrdinalHierarchicalRanker
from rare_signal.probabilistic.plackett_luce import (
    EditorialListSample,
    PlackettLuceDiagnostics,
    PlackettLuceRanker,
    RankedEditorialChoice,
)
from rare_signal.probabilistic.selection_bias import SelectionBiasCorrector, SelectionBiasReport
from rare_signal.probabilistic.survival_latency_model import (
    SurvivalCompletionEstimate,
    WeibullLatencySurvivalModel,
)
from rare_signal.probabilistic.training import (
    SplitDataset,
    TrainedModelSuite,
    build_split_dataset,
    fit_model_suite_for_seed,
)
from rare_signal.probabilistic.uncertainty import (
    compute_credible_interval,
    empirical_interval_coverage,
)

__all__ = [
    "AnnotatorAgreementReport",
    "BaselineRanker",
    "BayesianProbitRanker",
    "CalibratedJointRanker",
    "CalibrationMetrics",
    "CategoryPosterior",
    "CategoryConformalCalibration",
    "ComponentPredictions",
    "ConformalTierSet",
    "DecisionStump",
    "DirichletTierSmoother",
    "EditorialListSample",
    "EditorialTasteBreakdown",
    "EmpiricalBayesRanker",
    "EnsembleUncertaintySummary",
    "FEATURE_NAMES",
    "GradientBoostedResidualCalibrator",
    "HierarchicalVarianceEstimate",
    "IsotonicCalibrator",
    "MondrianConformalTierPredictor",
    "OptimizerTraceEntry",
    "OrdinalCalibrationDiagnostics",
    "OrdinalHierarchicalRanker",
    "PlackettLuceDiagnostics",
    "PlackettLuceRanker",
    "PlattCalibrator",
    "ProbitFitDiagnostics",
    "RankedEditorialChoice",
    "SelectionBiasCorrector",
    "SelectionBiasReport",
    "SmoothedTierDistribution",
    "SplitDataset",
    "SurvivalCompletionEstimate",
    "TrainedModelSuite",
    "WeibullLatencySurvivalModel",
    "aggregate_seed_predictions",
    "analyze_editorial_taste",
    "build_conformal_utility_band",
    "build_prompt_candidate_matrix",
    "build_split_dataset",
    "compute_annotator_agreement",
    "compute_credible_interval",
    "compute_ece_and_brier",
    "compute_ordinal_diagnostics",
    "compute_ordinal_rps",
    "empirical_interval_coverage",
    "extract_candidate_features",
    "fit_hierarchical_em",
    "fit_model_suite_for_seed",
    "rank_by_editorial_taste",
]

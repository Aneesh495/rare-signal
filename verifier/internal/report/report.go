package report

import (
	"fmt"

	"github.com/Aneesh495/rare-signal/verifier/internal/adjudication"
	"github.com/Aneesh495/rare-signal/verifier/internal/aliasaudit"
	"github.com/Aneesh495/rare-signal/verifier/internal/blindseal"
	"github.com/Aneesh495/rare-signal/verifier/internal/bundle"
	"github.com/Aneesh495/rare-signal/verifier/internal/calibcheck"
	"github.com/Aneesh495/rare-signal/verifier/internal/calibration"
	"github.com/Aneesh495/rare-signal/verifier/internal/calibrationcurve"
	"github.com/Aneesh495/rare-signal/verifier/internal/canonical"
	"github.com/Aneesh495/rare-signal/verifier/internal/cohortcheck"
	"github.com/Aneesh495/rare-signal/verifier/internal/conformal"
	"github.com/Aneesh495/rare-signal/verifier/internal/drift"
	"github.com/Aneesh495/rare-signal/verifier/internal/driftchron"
	"github.com/Aneesh495/rare-signal/verifier/internal/dslverify"
	"github.com/Aneesh495/rare-signal/verifier/internal/entityhygiene"
	"github.com/Aneesh495/rare-signal/verifier/internal/evindex"
	"github.com/Aneesh495/rare-signal/verifier/internal/hashaudit"
	"github.com/Aneesh495/rare-signal/verifier/internal/intervalbounds"
	"github.com/Aneesh495/rare-signal/verifier/internal/latencyhist"
	"github.com/Aneesh495/rare-signal/verifier/internal/manifest"
	"github.com/Aneesh495/rare-signal/verifier/internal/mondrian"
	"github.com/Aneesh495/rare-signal/verifier/internal/obsisolate"
	"github.com/Aneesh495/rare-signal/verifier/internal/plackett"
	"github.com/Aneesh495/rare-signal/verifier/internal/probitcheck"
	"github.com/Aneesh495/rare-signal/verifier/internal/proofverify"
	"github.com/Aneesh495/rare-signal/verifier/internal/replay"
	"github.com/Aneesh495/rare-signal/verifier/internal/rrfaudit"
	"github.com/Aneesh495/rare-signal/verifier/internal/schemaaudit"
	"github.com/Aneesh495/rare-signal/verifier/internal/scoring"
	"github.com/Aneesh495/rare-signal/verifier/internal/splits"
	"github.com/Aneesh495/rare-signal/verifier/internal/telemetrycheck"
	"github.com/Aneesh495/rare-signal/verifier/internal/tiercheck"
	"github.com/Aneesh495/rare-signal/verifier/internal/timetrial"
	"github.com/Aneesh495/rare-signal/verifier/internal/timing"
)

type VerifyReport struct {
	Passed             bool     `json:"passed"`
	FailureCode        string   `json:"failure_code,omitempty"`
	FailureReason      string   `json:"failure_reason,omitempty"`
	Profile            string   `json:"profile,omitempty"`
	CorpusRevision     string   `json:"corpus_revision,omitempty"`
	RulesetVersion     string   `json:"ruleset_version,omitempty"`
	VerifiedFiles      int      `json:"verified_files"`
	PromptsChecked     int      `json:"prompts_checked"`
	RankedSamplesCheck int      `json:"ranked_samples_checked"`
	RoundPointsChecked int      `json:"round_points_checked"`
	ChecksExecuted     []string `json:"checks_executed"`
}

func VerifyBundleDir(bundleDir string) VerifyReport {
	checks := make([]string, 0, 12)

	if _, code, err := hashaudit.AuditManifestSafety(bundleDir); err != nil {
		checks = append(checks, "manifest_path_and_hex_safety")
		return VerifyReport{Passed: false, FailureCode: code, FailureReason: err.Error(), ChecksExecuted: checks}
	}
	checks = append(checks, "manifest_path_and_hex_safety")

	m, code, err := manifest.VerifyDirectory(bundleDir)
	checks = append(checks, "manifest_sha256")
	if err != nil {
		return VerifyReport{Passed: false, FailureCode: code, FailureReason: err.Error(), ChecksExecuted: checks}
	}

	b, code, err := bundle.LoadBundle(bundleDir)
	checks = append(checks, "bundle_schema_load")
	if err != nil {
		return VerifyReport{Passed: false, FailureCode: code, FailureReason: err.Error(), ChecksExecuted: checks}
	}

	if code, err := splits.VerifyCorpusAndSplits(b); err != nil {
		checks = append(checks, "splits_and_leakage")
		return VerifyReport{Passed: false, FailureCode: code, FailureReason: err.Error(), ChecksExecuted: checks}
	}
	checks = append(checks, "splits_and_leakage")

	if code, err := canonical.VerifyNoAliasDoubleCountAndConfidence(b); err != nil {
		checks = append(checks, "alias_dedup_and_confidence")
		return VerifyReport{Passed: false, FailureCode: code, FailureReason: err.Error(), ChecksExecuted: checks}
	}
	checks = append(checks, "alias_dedup_and_confidence")

	if code, err := scoring.VerifyScoringAndReplay(b); err != nil {
		checks = append(checks, "independent_scoring_and_replay")
		return VerifyReport{Passed: false, FailureCode: code, FailureReason: err.Error(), ChecksExecuted: checks}
	}
	checks = append(checks, "independent_scoring_and_replay")

	if code, err := timing.VerifyBlindTimingAndLatencies(b); err != nil {
		checks = append(checks, "blind_timing_and_latencies")
		return VerifyReport{Passed: false, FailureCode: code, FailureReason: err.Error(), ChecksExecuted: checks}
	}
	checks = append(checks, "blind_timing_and_latencies")

	if code, err := calibration.VerifyRarityEvaluationAndMissCases(b); err != nil {
		checks = append(checks, "rarity_eval_and_miss_cases")
		return VerifyReport{Passed: false, FailureCode: code, FailureReason: err.Error(), ChecksExecuted: checks}
	}
	checks = append(checks, "rarity_eval_and_miss_cases")

	if code, err := adjudication.VerifyAdjudicationLedger(bundleDir); err != nil {
		checks = append(checks, "adjudication_role_and_revert")
		return VerifyReport{Passed: false, FailureCode: code, FailureReason: err.Error(), ChecksExecuted: checks}
	}
	checks = append(checks, "adjudication_role_and_revert")

	if code, err := dslverify.VerifyLexicalEligibility(b); err != nil {
		checks = append(checks, "dsl_lexical_eligibility")
		return VerifyReport{Passed: false, FailureCode: code, FailureReason: err.Error(), ChecksExecuted: checks}
	}
	checks = append(checks, "dsl_lexical_eligibility")

	if code, err := calibcheck.VerifyMultiSeedAndCalibrationBounds(bundleDir); err != nil {
		checks = append(checks, "multi_seed_calibration_bounds")
		return VerifyReport{Passed: false, FailureCode: code, FailureReason: err.Error(), ChecksExecuted: checks}
	}
	checks = append(checks, "multi_seed_calibration_bounds")

	if code, err := evindex.VerifyEvidenceIndex(bundleDir); err != nil {
		checks = append(checks, "evidence_index_audit")
		return VerifyReport{Passed: false, FailureCode: code, FailureReason: err.Error(), ChecksExecuted: checks}
	}
	checks = append(checks, "evidence_index_audit")

	if code, err := timetrial.VerifyRetrievalBenchmarks(bundleDir); err != nil {
		checks = append(checks, "retrieval_latency_and_cache_bounds")
		return VerifyReport{Passed: false, FailureCode: code, FailureReason: err.Error(), ChecksExecuted: checks}
	}
	checks = append(checks, "retrieval_latency_and_cache_bounds")

	if _, code, err := conformal.VerifySimplexAndRiskMonotonicity(b); err != nil {
		checks = append(checks, "conformal_simplex_and_cvar_monotonicity")
		return VerifyReport{Passed: false, FailureCode: code, FailureReason: err.Error(), ChecksExecuted: checks}
	}
	checks = append(checks, "conformal_simplex_and_cvar_monotonicity")

	if _, code, err := replay.AuditRoundReplayConsistency(b); err != nil {
		checks = append(checks, "independent_round_replay_conservation")
		return VerifyReport{Passed: false, FailureCode: code, FailureReason: err.Error(), ChecksExecuted: checks}
	}
	checks = append(checks, "independent_round_replay_conservation")

	if _, code, err := drift.AuditSplitBalanceAndCategoryCoverage(b); err != nil {
		checks = append(checks, "split_balance_and_category_diversity")
		return VerifyReport{Passed: false, FailureCode: code, FailureReason: err.Error(), ChecksExecuted: checks}
	}
	checks = append(checks, "split_balance_and_category_diversity")

	if _, code, err := aliasaudit.VerifyAliasAndHomonymIntegrity(b); err != nil {
		checks = append(checks, "alias_homonym_disambiguation_hygiene")
		return VerifyReport{Passed: false, FailureCode: code, FailureReason: err.Error(), ChecksExecuted: checks}
	}
	checks = append(checks, "alias_homonym_disambiguation_hygiene")

	if code, err := obsisolate.VerifyExternalObservationSeparation(b); err != nil {
		checks = append(checks, "external_observation_separation")
		return VerifyReport{Passed: false, FailureCode: code, FailureReason: err.Error(), ChecksExecuted: checks}
	}
	checks = append(checks, "external_observation_separation")

	if _, code, err := plackett.VerifyRankedUtilityOrdering(b); err != nil {
		checks = append(checks, "ranked_utility_monotonicity")
		return VerifyReport{Passed: false, FailureCode: code, FailureReason: err.Error(), ChecksExecuted: checks}
	}
	checks = append(checks, "ranked_utility_monotonicity")

	if _, code, err := mondrian.VerifyCategoryRepresentation(b); err != nil {
		checks = append(checks, "mondrian_category_representation")
		return VerifyReport{Passed: false, FailureCode: code, FailureReason: err.Error(), ChecksExecuted: checks}
	}
	checks = append(checks, "mondrian_category_representation")

	if code, err := telemetrycheck.VerifyTimingBudgets(b); err != nil {
		checks = append(checks, "telemetry_budget_bounds")
		return VerifyReport{Passed: false, FailureCode: code, FailureReason: err.Error(), ChecksExecuted: checks}
	}
	checks = append(checks, "telemetry_budget_bounds")

	if _, code, err := proofverify.VerifyEvidenceEpistemicTags(b); err != nil {
		checks = append(checks, "evidence_epistemic_tags")
		return VerifyReport{Passed: false, FailureCode: code, FailureReason: err.Error(), ChecksExecuted: checks}
	}
	checks = append(checks, "evidence_epistemic_tags")

	if _, code, err := schemaaudit.VerifyBundleSchemaHygiene(b); err != nil {
		checks = append(checks, "schema_id_and_timestamp_hygiene")
		return VerifyReport{Passed: false, FailureCode: code, FailureReason: err.Error(), ChecksExecuted: checks}
	}
	checks = append(checks, "schema_id_and_timestamp_hygiene")

	if _, code, err := latencyhist.ComputeAndVerifyLatencyQuantiles(b, 5000.0); err != nil {
		checks = append(checks, "latency_p95_quantile_bounds")
		return VerifyReport{Passed: false, FailureCode: code, FailureReason: err.Error(), ChecksExecuted: checks}
	}
	checks = append(checks, "latency_p95_quantile_bounds")

	if _, code, err := cohortcheck.VerifyPopularityMissCases(b); err != nil {
		checks = append(checks, "cohort_miss_case_consistency")
		return VerifyReport{Passed: false, FailureCode: code, FailureReason: err.Error(), ChecksExecuted: checks}
	}
	checks = append(checks, "cohort_miss_case_consistency")

	if _, code, err := intervalbounds.VerifyScoreAndRiskBounds(b); err != nil {
		checks = append(checks, "expected_points_and_cvar_bounds")
		return VerifyReport{Passed: false, FailureCode: code, FailureReason: err.Error(), ChecksExecuted: checks}
	}
	checks = append(checks, "expected_points_and_cvar_bounds")

	if _, code, err := calibrationcurve.VerifyTopKRecallMonotonicity(b); err != nil {
		checks = append(checks, "model_recall_score_range")
		return VerifyReport{Passed: false, FailureCode: code, FailureReason: err.Error(), ChecksExecuted: checks}
	}
	checks = append(checks, "model_recall_score_range")

	if _, code, err := tiercheck.VerifyLedgerTierConsistency(b); err != nil {
		checks = append(checks, "ledger_tier_and_top_membership")
		return VerifyReport{Passed: false, FailureCode: code, FailureReason: err.Error(), ChecksExecuted: checks}
	}
	checks = append(checks, "ledger_tier_and_top_membership")

	if _, code, err := entityhygiene.VerifyRankedOutputHygiene(b); err != nil {
		checks = append(checks, "ranked_utf8_and_alias_hygiene")
		return VerifyReport{Passed: false, FailureCode: code, FailureReason: err.Error(), ChecksExecuted: checks}
	}
	checks = append(checks, "ranked_utf8_and_alias_hygiene")

	if _, code, err := probitcheck.VerifyProbabilitySimplexAndIntervals(b); err != nil {
		checks = append(checks, "probability_simplex_and_bounds")
		return VerifyReport{Passed: false, FailureCode: code, FailureReason: err.Error(), ChecksExecuted: checks}
	}
	checks = append(checks, "probability_simplex_and_bounds")

	if _, code, err := rrfaudit.VerifyCandidateUniquenessAndOrder(b); err != nil {
		checks = append(checks, "candidate_uniqueness_and_order")
		return VerifyReport{Passed: false, FailureCode: code, FailureReason: err.Error(), ChecksExecuted: checks}
	}
	checks = append(checks, "candidate_uniqueness_and_order")

	if _, code, err := driftchron.AuditLedgerChronologyAndSplits(b); err != nil {
		checks = append(checks, "ledger_split_label_hygiene")
		return VerifyReport{Passed: false, FailureCode: code, FailureReason: err.Error(), ChecksExecuted: checks}
	}
	checks = append(checks, "ledger_split_label_hygiene")

	if _, code, err := blindseal.VerifyRoundEvaluationBounds(b); err != nil {
		checks = append(checks, "blind_round_evaluation_bounds")
		return VerifyReport{Passed: false, FailureCode: code, FailureReason: err.Error(), ChecksExecuted: checks}
	}
	checks = append(checks, "blind_round_evaluation_bounds")

	return VerifyReport{
		Passed:             true,
		Profile:            m.Profile,
		CorpusRevision:     m.CorpusRevision,
		RulesetVersion:     m.RulesetVersion,
		VerifiedFiles:      len(m.Files),
		PromptsChecked:     len(b.PromptLedger),
		RankedSamplesCheck: len(b.Ranked.Samples),
		RoundPointsChecked: b.RoundReplay.RoundState.TotalPoints,
		ChecksExecuted:     checks,
	}
}

func FormatSummary(r VerifyReport) string {
	if r.Passed {
		return fmt.Sprintf("VERIFY PASSED: files=%d prompts=%d samples=%d round_pts=%d",
			r.VerifiedFiles, r.PromptsChecked, r.RankedSamplesCheck, r.RoundPointsChecked)
	}
	return fmt.Sprintf("VERIFY REJECTED [%s]: %s", r.FailureCode, r.FailureReason)
}

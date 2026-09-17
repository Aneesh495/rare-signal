package bundle

import (
	"encoding/json"
	"fmt"
	"os"
	"path/filepath"
)

type CorpusReport struct {
	Passed                 bool           `json:"passed"`
	EntityCount            int            `json:"entity_count"`
	PromptCount            int            `json:"prompt_count"`
	CategoryCount          int            `json:"category_count"`
	Categories             []string       `json:"categories"`
	SplitCounts            map[string]int `json:"split_counts"`
	CrossSplitFamilyLeaks  int            `json:"cross_split_family_leaks"`
	ZeroValidPromptCount   int            `json:"zero_valid_prompt_count"`
	MultilingualCount      int            `json:"multilingual_prompt_count"`
	AmbiguousCount         int            `json:"ambiguous_prompt_count"`
}

type PromptLedgerEntry struct {
	PromptID            string         `json:"prompt_id"`
	FamilyID            string         `json:"family_id"`
	Category            string         `json:"category"`
	PromptText          string         `json:"prompt_text"`
	Split               string         `json:"split"`
	CreatedAtUTC        string         `json:"created_at_utc"`
	ExpectedAnswerIDs   []string       `json:"expected_answer_ids"`
	TopEditorialIDs     []string       `json:"top_editorial_ids"`
	TierAssignments     map[string]int `json:"tier_assignments"`
	HasZeroValidAnswers bool           `json:"has_zero_valid_answers"`
}

type ScoringRules struct {
	TierCount           int      `json:"tier_count"`
	TierPoints          []int    `json:"tier_points"`
	DepthMetresPerPoint int      `json:"depth_metres_per_point"`
	PromptsPerRound     int      `json:"prompts_per_round"`
	InvalidAnswerPoints int      `json:"invalid_answer_points"`
	TimeoutPoints       int      `json:"timeout_points"`
}

type EvidenceItem struct {
	RuleID          string  `json:"rule_id"`
	Direction       string  `json:"direction"`
	Summary         string  `json:"summary"`
	EpistemicStatus string  `json:"epistemic_status"`
}

type CandidateEstimate struct {
	CanonicalID          string         `json:"canonical_id"`
	ExactAnswerString    string         `json:"exact_answer_string"`
	Aliases              []string       `json:"aliases"`
	PAccepted            float64        `json:"p_accepted"`
	PTierGivenAccepted   []float64      `json:"p_tier_given_accepted"`
	PTopGivenAccepted    float64        `json:"p_top_given_accepted"`
	ExpectedPoints       float64        `json:"expected_points"`
	ExpectedDepthMetres  int            `json:"expected_depth_metres"`
	CVarPoints           float64        `json:"cvar_points"`
	PolicyUtility        float64        `json:"policy_utility"`
	EvidenceFor          []EvidenceItem `json:"evidence_for"`
	EvidenceAgainst      []EvidenceItem `json:"evidence_against"`
	DecisionTimestampUTC string         `json:"decision_timestamp_utc"`
	EpistemicStatus      string         `json:"epistemic_status"`
}

type PolicyResponse struct {
	RequestID         string              `json:"request_id"`
	PromptText        string              `json:"prompt_text"`
	Objective         string              `json:"objective"`
	ModelName         string              `json:"model_name"`
	ElapsedMs         float64             `json:"elapsed_ms"`
	UnknownPrediction bool                `json:"unknown_prediction"`
	Candidates        []CandidateEstimate `json:"candidates"`
	RecommendedAnswer *CandidateEstimate  `json:"recommended_answer"`
}

type RankedSample struct {
	PromptID            string         `json:"prompt_id"`
	FamilyID            string         `json:"family_id"`
	Split               string         `json:"split"`
	HasZeroValidAnswers bool           `json:"has_zero_valid_answers"`
	Response            PolicyResponse `json:"response"`
}

type RankedRecommendationsFile struct {
	ScoringRules ScoringRules   `json:"scoring_rules"`
	Samples      []RankedSample `json:"samples"`
}

type EvaluationDetail struct {
	SubmittedRaw        string `json:"submitted_raw"`
	ResolvedCanonicalID string `json:"resolved_canonical_id"`
	Accepted            bool   `json:"accepted"`
	TimedOut            bool   `json:"timed_out"`
	Tier                int    `json:"tier"`
	Points              int    `json:"points"`
	DepthMetres         int    `json:"depth_metres"`
}

type RoundPromptItem struct {
	PromptID             string            `json:"prompt_id"`
	BlindMode            bool              `json:"blind_mode"`
	LabelsRevealed       bool              `json:"labels_revealed"`
	DecisionTimestampUTC string            `json:"decision_timestamp_utc"`
	RevealTimestampUTC   string            `json:"reveal_timestamp_utc"`
	Evaluation           *EvaluationDetail `json:"evaluation"`
	TopEditorialIDs      []string          `json:"top_editorial_ids"`
}

type RoundState struct {
	RoundID           string            `json:"round_id"`
	BlindMode         bool              `json:"blind_mode"`
	TimerLimitSeconds float64           `json:"timer_limit_seconds"`
	Completed         bool              `json:"completed"`
	TotalPoints       int               `json:"total_points"`
	TotalDepthMetres  int               `json:"total_depth_metres"`
	Prompts           []RoundPromptItem `json:"prompts"`
}

type SubmissionStep struct {
	PromptID               string  `json:"prompt_id"`
	SubmittedRaw           string  `json:"submitted_raw"`
	ElapsedSeconds         float64 `json:"elapsed_seconds"`
	PreRevealLabelsRevealed bool   `json:"pre_reveal_labels_revealed"`
	DecisionTimestampUTC   string  `json:"decision_timestamp_utc"`
}

type RoundReplayFile struct {
	ScoringRules    ScoringRules     `json:"scoring_rules"`
	RoundState      RoundState       `json:"round_state"`
	SubmissionSteps []SubmissionStep `json:"submission_steps"`
}

type ModelSummary struct {
	ModelName                 string  `json:"model_name"`
	MeanRealizedScore         float64 `json:"mean_realized_score"`
	ValidityPrecision         float64 `json:"validity_precision"`
	TopRecallAt3              float64 `json:"top_recall_at_3"`
	AcceptanceECE             float64 `json:"acceptance_ece"`
	UnknownPredictionAccuracy float64 `json:"unknown_prediction_accuracy"`
}

type MissCase struct {
	PromptID                    string  `json:"prompt_id"`
	PopularityPickFamiliarity   float64 `json:"popularity_pick_familiarity"`
	PopularityPickRealizedTier  int     `json:"popularity_pick_realized_tier"`
	TopEditorialFamiliarity     float64 `json:"top_editorial_familiarity"`
}

type RarityEvalFile struct {
	LeakageAudit struct {
		Passed bool `json:"passed"`
	} `json:"leakage_audit"`
	ModelSummaries         map[string]ModelSummary `json:"model_summaries"`
	MissCases              []MissCase              `json:"miss_cases"`
	PrespecifiedGatePassed bool                    `json:"prespecified_gate_passed"`
}

type ObservationsReportFile struct {
	Summary struct {
		LocalGameRounds                int    `json:"local_game_rounds"`
		RepresentativeExternalCount    int    `json:"representative_external_count"`
		OfficialKrillionAccuracyStatus string `json:"official_krillion_accuracy_status"`
	} `json:"summary"`
}

type Bundle struct {
	Corpus       CorpusReport
	PromptLedger []PromptLedgerEntry
	Ranked       RankedRecommendationsFile
	RoundReplay  RoundReplayFile
	RarityEval   RarityEvalFile
	Observations ObservationsReportFile
}

func readJSON(path string, target any) error {
	raw, err := os.ReadFile(path)
	if err != nil {
		return err
	}
	return json.Unmarshal(raw, target)
}

func LoadBundle(dir string) (*Bundle, string, error) {
	var b Bundle
	if err := readJSON(filepath.Join(dir, "corpus_report.json"), &b.Corpus); err != nil {
		return nil, "CORRUPT_CORPUS_REPORT", fmt.Errorf("corpus_report.json: %w", err)
	}
	if err := readJSON(filepath.Join(dir, "prompt_ledger.json"), &b.PromptLedger); err != nil {
		return nil, "CORRUPT_PROMPT_LEDGER", fmt.Errorf("prompt_ledger.json: %w", err)
	}
	if err := readJSON(filepath.Join(dir, "ranked_recommendations.json"), &b.Ranked); err != nil {
		return nil, "CORRUPT_RANKED", fmt.Errorf("ranked_recommendations.json: %w", err)
	}
	if err := readJSON(filepath.Join(dir, "round_replay.json"), &b.RoundReplay); err != nil {
		return nil, "CORRUPT_ROUND_REPLAY", fmt.Errorf("round_replay.json: %w", err)
	}
	if err := readJSON(filepath.Join(dir, "rarity_eval.json"), &b.RarityEval); err != nil {
		return nil, "CORRUPT_RARITY_EVAL", fmt.Errorf("rarity_eval.json: %w", err)
	}
	if err := readJSON(filepath.Join(dir, "observations_report.json"), &b.Observations); err != nil {
		return nil, "CORRUPT_OBSERVATIONS", fmt.Errorf("observations_report.json: %w", err)
	}
	return &b, "", nil
}

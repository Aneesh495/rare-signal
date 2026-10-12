package calibcheck

import (
	"encoding/json"
	"fmt"
	"math"
	"os"
	"path/filepath"
)

type seedAgg struct {
	ModelName          string  `json:"model_name"`
	Seeds              []int   `json:"seeds"`
	RealizedScoreMean  float64 `json:"realized_score_mean"`
	RealizedScoreStd   float64 `json:"realized_score_std"`
	TopRecallAt3Mean   float64 `json:"top_recall_at_3_mean"`
	AcceptanceECEMean  float64 `json:"acceptance_ece_mean"`
	OrdinalRPSMean     float64 `json:"ordinal_rps_mean"`
}

type evalCalibDoc struct {
	Seeds               []int              `json:"seeds"`
	MultiSeedAggregates map[string]seedAgg `json:"multi_seed_aggregates"`
	TopicHoldoutCats    []string           `json:"topic_holdout_categories"`
}

func VerifyMultiSeedAndCalibrationBounds(bundleDir string) (string, error) {
	raw, err := os.ReadFile(filepath.Join(bundleDir, "rarity_eval.json"))
	if err != nil {
		return "CORRUPT_RARITY_EVAL", err
	}
	var doc evalCalibDoc
	if err := json.Unmarshal(raw, &doc); err != nil {
		return "CORRUPT_RARITY_EVAL", err
	}
	if len(doc.Seeds) < 3 {
		return "INSUFFICIENT_SEEDS", fmt.Errorf("only %d training seeds recorded (< 3)", len(doc.Seeds))
	}
	if len(doc.TopicHoldoutCats) < 2 {
		return "INSUFFICIENT_TOPIC_HOLDOUTS", fmt.Errorf("only %d topic holdout categories (< 2)", len(doc.TopicHoldoutCats))
	}
	joint, ok := doc.MultiSeedAggregates["calibrated_joint"]
	if !ok {
		return "MISSING_MULTI_SEED_JOINT", fmt.Errorf("missing calibrated_joint in multi_seed_aggregates")
	}
	if math.IsNaN(joint.AcceptanceECEMean) || joint.AcceptanceECEMean > 0.15 {
		return "CALIBRATION_ECE_EXCEEDED", fmt.Errorf("calibrated_joint mean ECE %.4f exceeds 0.15", joint.AcceptanceECEMean)
	}
	if math.IsNaN(joint.OrdinalRPSMean) || joint.OrdinalRPSMean > 0.30 {
		return "ORDINAL_RPS_EXCEEDED", fmt.Errorf("calibrated_joint ordinal RPS %.4f exceeds 0.30", joint.OrdinalRPSMean)
	}
	return "", nil
}

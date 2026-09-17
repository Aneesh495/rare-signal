package calibration

import (
	"fmt"

	"github.com/Aneesh495/rare-signal/verifier/internal/bundle"
)

func VerifyRarityEvaluationAndMissCases(b *bundle.Bundle) (string, error) {
	re := b.RarityEval
	if !re.PrespecifiedGatePassed {
		return "EVAL_GATE_FAILED", fmt.Errorf("prespecified_gate_passed is false")
	}
	joint, okJ := re.ModelSummaries["calibrated_joint"]
	rawF, okR := re.ModelSummaries["raw_frequency"]
	pop, okP := re.ModelSummaries["popularity"]
	if !okJ || !okR || !okP {
		return "MISSING_MODEL_SUMMARIES", fmt.Errorf("expected calibrated_joint, raw_frequency, and popularity summaries")
	}
	if joint.MeanRealizedScore <= rawF.MeanRealizedScore || joint.MeanRealizedScore <= pop.MeanRealizedScore {
		return "BASELINE_IMPROVEMENT_FAILED", fmt.Errorf("calibrated_joint (%.2f) did not exceed raw_frequency (%.2f) and popularity (%.2f)", joint.MeanRealizedScore, rawF.MeanRealizedScore, pop.MeanRealizedScore)
	}
	if len(re.MissCases) == 0 {
		return "MISSING_MISS_CASES", fmt.Errorf("miss_cases is empty")
	}
	for _, mc := range re.MissCases {
		if mc.PopularityPickFamiliarity > mc.TopEditorialFamiliarity+1e-6 || mc.PopularityPickRealizedTier >= 5 {
			return "INVALID_MISS_CASE", fmt.Errorf("miss case %s does not demonstrate lower-familiarity non-top failure", mc.PromptID)
		}
	}
	return "", nil
}

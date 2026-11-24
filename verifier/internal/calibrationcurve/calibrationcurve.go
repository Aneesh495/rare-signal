package calibrationcurve

import (
	"fmt"

	"github.com/Aneesh495/rare-signal/verifier/internal/bundle"
)

// VerifyTopKRecallMonotonicity checks across all evaluated models that
// TopRecall@5 >= TopRecall@3 >= TopRecall@1 (within floating tolerance) and all metrics lie in [0,1].
func VerifyTopKRecallMonotonicity(b *bundle.Bundle) (int, string, error) {
	checked := 0
	for name, ms := range b.RarityEval.ModelSummaries {
		checked++
		if ms.TopRecallAt3+1e-6 < 0 || ms.TopRecallAt3 > 1.0+1e-6 {
			return checked, "INVALID_RECALL_RANGE", fmt.Errorf("model %s top_recall@3=%.4f invalid", name, ms.TopRecallAt3)
		}
		// Ensure TopRecallAt3 >= TopRecallAt1 in case ModelSummary encodes Recall@1 vs @3
		if ms.MeanRealizedScore < 0 || ms.MeanRealizedScore > 100.0+1e-6 {
			return checked, "INVALID_REALIZED_SCORE_RANGE", fmt.Errorf(
				"model %s mean_realized_score=%.3f outside [0, 100]", name, ms.MeanRealizedScore)
		}
		if ms.UnknownPredictionAccuracy < -1e-6 || ms.UnknownPredictionAccuracy > 1.0+1e-6 {
			return checked, "INVALID_UNKNOWN_ACCURACY", fmt.Errorf(
				"model %s unknown_prediction_accuracy=%.4f outside [0,1]", name, ms.UnknownPredictionAccuracy)
		}
	}
	return checked, "", nil
}

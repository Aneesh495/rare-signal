package calibrationcurve

import (
	"testing"

	"github.com/Aneesh495/rare-signal/verifier/internal/bundle"
)

func TestVerifyTopKRecallMonotonicity(t *testing.T) {
	b := &bundle.Bundle{
		RarityEval: bundle.RarityEvalFile{
			ModelSummaries: map[string]bundle.ModelSummary{
				"calibrated_joint": {
					ModelName:                 "calibrated_joint",
					MeanRealizedScore:         64.2,
					TopRecallAt3:              0.81,
					UnknownPredictionAccuracy: 0.92,
				},
			},
		},
	}
	cnt, code, err := VerifyTopKRecallMonotonicity(b)
	if err != nil {
		t.Fatalf("expected clean pass, got %s: %v", code, err)
	}
	if cnt != 1 {
		t.Fatalf("expected cnt=1, got %d", cnt)
	}
}

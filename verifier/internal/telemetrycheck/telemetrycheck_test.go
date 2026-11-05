package telemetrycheck

import (
	"testing"

	"github.com/Aneesh495/rare-signal/verifier/internal/bundle"
)

func TestVerifyTimingBudgets(t *testing.T) {
	b := &bundle.Bundle{
		Ranked: bundle.RankedRecommendationsFile{
			Samples: []bundle.RankedSample{
				{PromptID: "p1", Response: bundle.PolicyResponse{ElapsedMs: 14.5}},
			},
		},
		RarityEval: bundle.RarityEvalFile{
			ModelSummaries: map[string]bundle.ModelSummary{
				"calibrated_joint": {ModelName: "calibrated_joint", AcceptanceECE: 0.04, ValidityPrecision: 0.96},
			},
		},
	}
	if code, err := VerifyTimingBudgets(b); err != nil {
		t.Fatalf("expected pass, got %s: %v", code, err)
	}
	b.Ranked.Samples[0].Response.ElapsedMs = 26000.0
	if code, err := VerifyTimingBudgets(b); err == nil || code != "TIMER_BUDGET_BLOWUP" {
		t.Fatalf("expected TIMER_BUDGET_BLOWUP, got %s: %v", code, err)
	}
}

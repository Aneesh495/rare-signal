package latencyhist

import (
	"testing"

	"github.com/Aneesh495/rare-signal/verifier/internal/bundle"
)

func TestComputeAndVerifyLatencyQuantiles(t *testing.T) {
	b := &bundle.Bundle{
		Ranked: bundle.RankedRecommendationsFile{
			Samples: []bundle.RankedSample{
				{PromptID: "a", Response: bundle.PolicyResponse{ElapsedMs: 2.0}},
				{PromptID: "b", Response: bundle.PolicyResponse{ElapsedMs: 5.0}},
				{PromptID: "c", Response: bundle.PolicyResponse{ElapsedMs: 9.0}},
			},
		},
	}
	sum, code, err := ComputeAndVerifyLatencyQuantiles(b, 500.0)
	if err != nil {
		t.Fatalf("expected pass, got %s: %v", code, err)
	}
	if sum.P50Ms != 5.0 {
		t.Fatalf("expected P50=5.0, got %.2f", sum.P50Ms)
	}
}

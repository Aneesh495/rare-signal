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

func TestP95UsesBenchmarksLinearPercentileForSmallSamples(t *testing.T) {
	b := &bundle.Bundle{Ranked: bundle.RankedRecommendationsFile{
		Samples: []bundle.RankedSample{
			{PromptID: "slow", Response: bundle.PolicyResponse{ElapsedMs: 10}},
			{PromptID: "fast", Response: bundle.PolicyResponse{ElapsedMs: 2}},
		},
	}}
	sum, code, err := ComputeAndVerifyLatencyQuantiles(b, 9)
	if sum.P50Ms != 6 || sum.P95Ms < 9.599999 || sum.P95Ms > 9.600001 || sum.MaxMs != 10 {
		t.Fatalf("expected p50=6, p95=9.6, max=10 for [2, 10], got %+v", sum)
	}
	if code != "LATENCY_P95_SLA_EXCEEDED" || err == nil {
		t.Fatalf("p95 must exceed the 9ms limit: %s %v", code, err)
	}
	if _, code, err := ComputeAndVerifyLatencyQuantiles(b, 10); code != "" || err != nil {
		t.Fatalf("the same sample should pass a 10ms limit: %s %v", code, err)
	}
}

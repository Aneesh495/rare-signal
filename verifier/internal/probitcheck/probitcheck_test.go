package probitcheck

import (
	"testing"

	"github.com/Aneesh495/rare-signal/verifier/internal/bundle"
)

func TestVerifyProbabilitySimplexAcceptsValid(t *testing.T) {
	b := &bundle.Bundle{}
	b.Ranked.ScoringRules.TierCount = 5
	b.Ranked.Samples = []bundle.RankedSample{
		{
			PromptID: "p1",
			Response: bundle.PolicyResponse{
				Candidates: []bundle.CandidateEstimate{
					{
						CanonicalID:        "ent_1",
						PAccepted:          0.91,
						PTopGivenAccepted:  0.42,
						PTierGivenAccepted: []float64{0.05, 0.15, 0.28, 0.32, 0.20},
					},
				},
			},
		},
	}
	res, code, err := VerifyProbabilitySimplexAndIntervals(b)
	if err != nil {
		t.Fatalf("unexpected error (%s): %v", code, err)
	}
	if res.CandidatesAudited != 1 {
		t.Fatalf("expected 1 audited candidate, got %d", res.CandidatesAudited)
	}
}

func TestVerifyProbabilitySimplexRejectsBrokenSum(t *testing.T) {
	b := &bundle.Bundle{}
	b.Ranked.ScoringRules.TierCount = 5
	b.Ranked.Samples = []bundle.RankedSample{
		{
			PromptID: "p1",
			Response: bundle.PolicyResponse{
				Candidates: []bundle.CandidateEstimate{
					{
						CanonicalID:        "ent_1",
						PAccepted:          0.91,
						PTopGivenAccepted:  0.42,
						PTierGivenAccepted: []float64{0.50, 0.50, 0.50, 0.10, 0.10},
					},
				},
			},
		},
	}
	_, code, err := VerifyProbabilitySimplexAndIntervals(b)
	if err == nil || code != "PROBABILITY_SIMPLEX_VIOLATION" {
		t.Fatalf("expected PROBABILITY_SIMPLEX_VIOLATION, got code=%s err=%v", code, err)
	}
}

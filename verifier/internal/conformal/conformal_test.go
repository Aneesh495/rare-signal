package conformal

import (
	"testing"

	"github.com/Aneesh495/rare-signal/verifier/internal/bundle"
)

func TestVerifySimplexAndRiskMonotonicity(t *testing.T) {
	b := &bundle.Bundle{
		Ranked: bundle.RankedRecommendationsFile{
			ScoringRules: bundle.ScoringRules{
				TierCount:           5,
				TierPoints:          []int{10, 25, 50, 75, 100},
				DepthMetresPerPoint: 10,
			},
			Samples: []bundle.RankedSample{
				{
					PromptID: "p1",
					Response: bundle.PolicyResponse{
						Candidates: []bundle.CandidateEstimate{
							{
								CanonicalID:         "country:nauru",
								PAccepted:           0.91,
								PTierGivenAccepted:  []float64{0.05, 0.10, 0.15, 0.30, 0.40},
								PTopGivenAccepted:   0.40,
								ExpectedPoints:      70.25,
								ExpectedDepthMetres: 703,
								CVarPoints:          42.0,
							},
						},
					},
				},
			},
		},
	}
	stats, code, err := VerifySimplexAndRiskMonotonicity(b)
	if err != nil {
		t.Fatalf("expected pass, got code=%s err=%v", code, err)
	}
	if stats.CheckedCandidates != 1 {
		t.Fatalf("expected 1 checked candidate, got %d", stats.CheckedCandidates)
	}

	b.Ranked.Samples[0].Response.Candidates[0].CVarPoints = 85.0
	_, code, err = VerifySimplexAndRiskMonotonicity(b)
	if err == nil || code != "CVAR_MONOTONICITY_VIOLATION" {
		t.Fatalf("expected CVAR_MONOTONICITY_VIOLATION, got code=%s err=%v", code, err)
	}
}

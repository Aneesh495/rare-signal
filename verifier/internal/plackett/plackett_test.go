package plackett

import (
	"testing"

	"github.com/Aneesh495/rare-signal/verifier/internal/bundle"
)

func TestVerifyRankedUtilityOrdering(t *testing.T) {
	b := &bundle.Bundle{
		Ranked: bundle.RankedRecommendationsFile{
			Samples: []bundle.RankedSample{
				{
					PromptID: "p1",
					Response: bundle.PolicyResponse{
						UnknownPrediction: false,
						RecommendedAnswer: &bundle.CandidateEstimate{CanonicalID: "c1", PolicyUtility: 0.88},
						Candidates: []bundle.CandidateEstimate{
							{CanonicalID: "c1", PolicyUtility: 0.88},
							{CanonicalID: "c2", PolicyUtility: 0.54},
						},
					},
				},
			},
		},
	}
	sum, code, err := VerifyRankedUtilityOrdering(b)
	if err != nil {
		t.Fatalf("expected clean pass, got %s: %v", code, err)
	}
	if sum.PairsChecked != 1 {
		t.Fatalf("expected 1 pair checked, got %d", sum.PairsChecked)
	}

	b.Ranked.Samples[0].Response.Candidates[1].PolicyUtility = 0.99
	_, code, err = VerifyRankedUtilityOrdering(b)
	if err == nil || code != "UTILITY_RANKING_INVERSION" {
		t.Fatalf("expected UTILITY_RANKING_INVERSION, got %s: %v", code, err)
	}
}

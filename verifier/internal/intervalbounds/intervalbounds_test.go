package intervalbounds

import (
	"testing"

	"github.com/Aneesh495/rare-signal/verifier/internal/bundle"
)

func TestVerifyScoreAndRiskBounds(t *testing.T) {
	b := &bundle.Bundle{
		Ranked: bundle.RankedRecommendationsFile{
			ScoringRules: bundle.ScoringRules{TierPoints: []int{10, 25, 50, 75, 100}},
			Samples: []bundle.RankedSample{
				{
					PromptID: "p1",
					Response: bundle.PolicyResponse{
						Candidates: []bundle.CandidateEstimate{
							{CanonicalID: "c1", ExpectedPoints: 72.5, CVarPoints: 38.0},
						},
					},
				},
			},
		},
	}
	st, code, err := VerifyScoreAndRiskBounds(b)
	if err != nil {
		t.Fatalf("expected clean pass, got %s: %v", code, err)
	}
	if st.CandidatesVerified != 1 {
		t.Fatalf("expected 1 verified, got %d", st.CandidatesVerified)
	}
	b.Ranked.Samples[0].Response.Candidates[0].ExpectedPoints = 150.0
	_, code, err = VerifyScoreAndRiskBounds(b)
	if err == nil || code != "EXPECTED_POINTS_OUT_OF_RANGE" {
		t.Fatalf("expected EXPECTED_POINTS_OUT_OF_RANGE, got %s: %v", code, err)
	}
}

package canonical

import (
	"testing"

	"github.com/Aneesh495/rare-signal/verifier/internal/bundle"
)

func TestRejectsAliasDoubleCount(t *testing.T) {
	b := &bundle.Bundle{
		Ranked: bundle.RankedRecommendationsFile{
			Samples: []bundle.RankedSample{
				{
					PromptID: "p1",
					Response: bundle.PolicyResponse{
						Candidates: []bundle.CandidateEstimate{
							{
								CanonicalID:        "country:sri_lanka",
								ExactAnswerString:  "Sri Lanka",
								PAccepted:          0.9,
								PTierGivenAccepted: []float64{0.2, 0.2, 0.2, 0.2, 0.2},
							},
							{
								CanonicalID:        "country:sri_lanka",
								ExactAnswerString:  "Ceylon",
								PAccepted:          0.8,
								PTierGivenAccepted: []float64{0.2, 0.2, 0.2, 0.2, 0.2},
							},
						},
					},
				},
			},
		},
	}
	code, err := VerifyNoAliasDoubleCountAndConfidence(b)
	if err == nil || code != "ALIAS_DOUBLE_COUNT" {
		t.Fatalf("expected ALIAS_DOUBLE_COUNT, got code=%s err=%v", code, err)
	}
}

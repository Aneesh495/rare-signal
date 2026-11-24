package entityhygiene

import (
	"testing"

	"github.com/Aneesh495/rare-signal/verifier/internal/bundle"
)

func TestVerifyRankedOutputHygiene(t *testing.T) {
	b := &bundle.Bundle{
		Ranked: bundle.RankedRecommendationsFile{
			Samples: []bundle.RankedSample{
				{
					PromptID: "p1",
					Response: bundle.PolicyResponse{
						Candidates: []bundle.CandidateEstimate{
							{
								CanonicalID:       "country:sri_lanka",
								ExactAnswerString: "Sri Lanka",
								Aliases:           []string{"Sri Lanka", "Ceylon"},
							},
						},
					},
				},
			},
		},
	}
	cnt, code, err := VerifyRankedOutputHygiene(b)
	if err != nil {
		t.Fatalf("expected clean pass, got %s: %v", code, err)
	}
	if cnt != 1 {
		t.Fatalf("expected count=1, got %d", cnt)
	}
}

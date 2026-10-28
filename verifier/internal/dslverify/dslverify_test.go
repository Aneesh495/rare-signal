package dslverify

import (
	"testing"

	"github.com/Aneesh495/rare-signal/verifier/internal/bundle"
)

func TestVerifyLexicalEligibility(t *testing.T) {
	b := &bundle.Bundle{
		Ranked: bundle.RankedRecommendationsFile{
			Samples: []bundle.RankedSample{
				{
					PromptID: "p1",
					Response: bundle.PolicyResponse{
						PromptText: "Name a chemical element starting with Y",
						RecommendedAnswer: &bundle.CandidateEstimate{
							CanonicalID:       "elem:ytterbium",
							ExactAnswerString: "Ytterbium",
						},
					},
				},
			},
		},
	}
	if code, err := VerifyLexicalEligibility(b); err != nil {
		t.Fatalf("expected pass, got %s: %v", code, err)
	}

	b.Ranked.Samples[0].Response.RecommendedAnswer.ExactAnswerString = "Cobalt"
	if code, err := VerifyLexicalEligibility(b); err == nil || code != "LEXICAL_CONSTRAINT_VIOLATION" {
		t.Fatalf("expected LEXICAL_CONSTRAINT_VIOLATION, got %s: %v", code, err)
	}
}

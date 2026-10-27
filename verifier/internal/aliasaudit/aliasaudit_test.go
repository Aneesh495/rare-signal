package aliasaudit

import (
	"testing"

	"github.com/Aneesh495/rare-signal/verifier/internal/bundle"
)

func TestVerifyAliasAndHomonymIntegrity(t *testing.T) {
	b := &bundle.Bundle{
		Ranked: bundle.RankedRecommendationsFile{
			Samples: []bundle.RankedSample{
				{
					PromptID: "q1",
					Response: bundle.PolicyResponse{
						Candidates: []bundle.CandidateEstimate{
							{CanonicalID: "bird:quetzal", ExactAnswerString: "Quetzal (bird)"},
							{CanonicalID: "curr:quetzal", ExactAnswerString: "Quetzal (currency)"},
						},
					},
				},
			},
		},
	}
	sum, code, err := VerifyAliasAndHomonymIntegrity(b)
	if err != nil {
		t.Fatalf("expected pass, got %s: %v", code, err)
	}
	if sum.DisambiguatedCount != 2 {
		t.Fatalf("expected 2 disambiguated items, got %d", sum.DisambiguatedCount)
	}

	b.Ranked.Samples[0].Response.Candidates = []bundle.CandidateEstimate{
		{CanonicalID: "bird:quetzal", ExactAnswerString: "Quetzal"},
		{CanonicalID: "curr:quetzal", ExactAnswerString: "Quetzal"},
	}
	_, code, err = VerifyAliasAndHomonymIntegrity(b)
	if err == nil || code != "UNQUALIFIED_HOMONYM_SURFACE" {
		t.Fatalf("expected UNQUALIFIED_HOMONYM_SURFACE, got %s: %v", code, err)
	}
}

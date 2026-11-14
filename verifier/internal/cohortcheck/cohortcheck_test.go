package cohortcheck

import (
	"testing"

	"github.com/Aneesh495/rare-signal/verifier/internal/bundle"
)

func TestVerifyPopularityMissCases(t *testing.T) {
	b := &bundle.Bundle{
		RarityEval: bundle.RarityEvalFile{
			MissCases: []bundle.MissCase{
				{
					PromptID:                   "p1",
					PopularityPickFamiliarity:  0.18,
					PopularityPickRealizedTier: 1,
					TopEditorialFamiliarity:    0.26,
				},
			},
		},
	}
	audit, code, err := VerifyPopularityMissCases(b)
	if err != nil {
		t.Fatalf("expected clean pass, got %s: %v", code, err)
	}
	if audit.TotalCases != 1 {
		t.Fatalf("expected 1 miss case, got %d", audit.TotalCases)
	}

	b.RarityEval.MissCases[0].PopularityPickRealizedTier = 5
	_, code, err = VerifyPopularityMissCases(b)
	if err == nil || code != "COHORT_MISS_CASE_CONTRADICTION" {
		t.Fatalf("expected COHORT_MISS_CASE_CONTRADICTION, got %s: %v", code, err)
	}
}

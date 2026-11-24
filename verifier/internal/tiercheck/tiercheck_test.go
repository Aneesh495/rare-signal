package tiercheck

import (
	"testing"

	"github.com/Aneesh495/rare-signal/verifier/internal/bundle"
)

func TestVerifyLedgerTierConsistency(t *testing.T) {
	b := &bundle.Bundle{
		PromptLedger: []bundle.PromptLedgerEntry{
			{
				PromptID:          "p1",
				ExpectedAnswerIDs: []string{"c:1", "c:2"},
				TopEditorialIDs:   []string{"c:2"},
				TierAssignments:   map[string]int{"c:1": 2, "c:2": 5},
			},
		},
	}
	st, code, err := VerifyLedgerTierConsistency(b)
	if err != nil {
		t.Fatalf("expected clean pass, got %s: %v", code, err)
	}
	if st.TopEditorialCount != 1 {
		t.Fatalf("expected 1 top editorial entry, got %d", st.TopEditorialCount)
	}

	b.PromptLedger[0].TopEditorialIDs = []string{"c:missing"}
	_, code, err = VerifyLedgerTierConsistency(b)
	if err == nil || code != "TOP_EDITORIAL_NOT_IN_EXPECTED" {
		t.Fatalf("expected TOP_EDITORIAL_NOT_IN_EXPECTED, got %s: %v", code, err)
	}
}

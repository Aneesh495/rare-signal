package schemaaudit

import (
	"testing"

	"github.com/Aneesh495/rare-signal/verifier/internal/bundle"
)

func TestVerifyBundleSchemaHygiene(t *testing.T) {
	b := &bundle.Bundle{
		PromptLedger: []bundle.PromptLedgerEntry{
			{PromptID: "p1", FamilyID: "f1", CreatedAtUTC: "2026-12-05T00:00:00Z"},
			{PromptID: "p2", FamilyID: "f2", CreatedAtUTC: "2026-12-05T01:00:00Z"},
		},
		Ranked: bundle.RankedRecommendationsFile{
			Samples: []bundle.RankedSample{{PromptID: "p1"}, {PromptID: "p2"}},
		},
	}
	stats, code, err := VerifyBundleSchemaHygiene(b)
	if err != nil {
		t.Fatalf("expected clean pass, got %s: %v", code, err)
	}
	if stats.UniquePromptIDs != 2 || stats.TimestampsValid != 2 {
		t.Fatalf("unexpected stats: %+v", stats)
	}

	b.PromptLedger[1].PromptID = "p1"
	_, code, err = VerifyBundleSchemaHygiene(b)
	if err == nil || code != "DUPLICATE_PROMPT_ID" {
		t.Fatalf("expected DUPLICATE_PROMPT_ID, got %s: %v", code, err)
	}
}

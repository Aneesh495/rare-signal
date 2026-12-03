package driftchron

import (
	"testing"

	"github.com/Aneesh495/rare-signal/verifier/internal/bundle"
)

func TestAuditLedgerChronologyRejectsBadSplit(t *testing.T) {
	b := &bundle.Bundle{
		Corpus: bundle.CorpusReport{PromptCount: 1},
		PromptLedger: []bundle.PromptLedgerEntry{
			{
				PromptID:   "p1",
				FamilyID:   "f1",
				Category:   "Geography",
				PromptText: "Name an island",
				Split:      "leaked_split",
			},
		},
	}
	_, code, err := AuditLedgerChronologyAndSplits(b)
	if err == nil || code != "INVALID_SPLIT_LABEL" {
		t.Fatalf("expected INVALID_SPLIT_LABEL, got code=%s err=%v", code, err)
	}
}

func TestAuditLedgerChronologyAcceptsBalancedSplit(t *testing.T) {
	b := &bundle.Bundle{
		Corpus: bundle.CorpusReport{
			PromptCount: 2,
			SplitCounts: map[string]int{"train": 1, "untouched_holdout": 1},
		},
		PromptLedger: []bundle.PromptLedgerEntry{
			{PromptID: "p1", FamilyID: "f1", Category: "Geography", PromptText: "Prompt A", Split: "train"},
			{PromptID: "p2", FamilyID: "f2", Category: "Science", PromptText: "Prompt B", Split: "untouched_holdout"},
		},
	}
	res, code, err := AuditLedgerChronologyAndSplits(b)
	if err != nil {
		t.Fatalf("unexpected error (%s): %v", code, err)
	}
	if res.DistinctSplits != 2 || res.ObservedCategories != 2 {
		t.Fatalf("unexpected summary: %+v", res)
	}
}

package splits

import (
	"fmt"
	"testing"

	"github.com/Aneesh495/rare-signal/verifier/internal/bundle"
)

func TestVerifyCorpusAndSplits(t *testing.T) {
	b := &bundle.Bundle{}
	cats := []string{
		"Geography", "Science", "Astronomy", "Biology",
		"History", "Literature", "Music", "Food",
	}
	for i := 0; i < 1000; i++ {
		split := "train"
		if i >= 750 && i < 850 {
			split = "val"
		} else if i >= 850 {
			split = "test"
		}
		b.PromptLedger = append(b.PromptLedger, bundle.PromptLedgerEntry{
			PromptID:   fmt.Sprintf("p_%d", i),
			FamilyID:   fmt.Sprintf("fam_%d", i),
			Category:   cats[i%len(cats)],
			PromptText: fmt.Sprintf("Prompt text number %d", i),
			Split:      split,
		})
	}
	b.Corpus.PromptCount = 1000
	b.Corpus.Passed = true
	b.RarityEval.LeakageAudit.Passed = true

	if code, err := VerifyCorpusAndSplits(b); err != nil {
		t.Fatalf("expected clean pass, got %s: %v", code, err)
	}

	b.PromptLedger[900].FamilyID = "fam_0"
	if code, err := VerifyCorpusAndSplits(b); err == nil || code != "SPLIT_LEAKAGE" {
		t.Fatalf("expected SPLIT_LEAKAGE, got %s: %v", code, err)
	}
}

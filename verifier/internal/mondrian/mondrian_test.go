package mondrian

import (
	"fmt"
	"testing"

	"github.com/Aneesh495/rare-signal/verifier/internal/bundle"
)

func TestVerifyCategoryRepresentation(t *testing.T) {
	b := &bundle.Bundle{}
	b.Corpus.MultilingualCount = 12
	cats := []string{"Geography", "Science", "Astronomy", "Biology", "History", "Literature", "Music", "Food"}
	for i := 0; i < 24; i++ {
		b.PromptLedger = append(b.PromptLedger, bundle.PromptLedgerEntry{
			PromptID: fmt.Sprintf("p%d", i),
			Category: cats[i%len(cats)],
		})
	}
	stats, code, err := VerifyCategoryRepresentation(b)
	if err != nil {
		t.Fatalf("expected clean pass, got %s: %v", code, err)
	}
	if stats.CategoryCount != 8 || stats.MinPromptsPerCat != 3 {
		t.Fatalf("unexpected stats: %+v", stats)
	}
}

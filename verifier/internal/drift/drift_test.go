package drift

import (
	"fmt"
	"testing"

	"github.com/Aneesh495/rare-signal/verifier/internal/bundle"
)

func TestAuditSplitBalanceAndCategoryCoverage(t *testing.T) {
	b := &bundle.Bundle{}
	cats := []string{"Geography", "Science", "History", "Literature", "Astronomy", "Biology", "Music"}
	for i, c := range cats {
		b.PromptLedger = append(b.PromptLedger,
			bundle.PromptLedgerEntry{PromptID: fmt.Sprintf("tr_%d", i), Category: c, Split: "train"},
			bundle.PromptLedgerEntry{PromptID: fmt.Sprintf("va_%d", i), Category: c, Split: "val"},
			bundle.PromptLedgerEntry{PromptID: fmt.Sprintf("te_%d", i), Category: c, Split: "test"},
		)
	}
	stats, code, err := AuditSplitBalanceAndCategoryCoverage(b)
	if err != nil {
		t.Fatalf("expected clean pass, got %s: %v", code, err)
	}
	if stats.UniqueCatsTest != 7 {
		t.Fatalf("expected 7 test categories, got %d", stats.UniqueCatsTest)
	}
}

package driftchron

import (
	"fmt"
	"strings"

	"github.com/Aneesh495/rare-signal/verifier/internal/bundle"
)

type ChronologicalAuditSummary struct {
	LedgerPromptsChecked int
	DistinctSplits       int
	ObservedCategories   int
}

var allowedSplits = map[string]bool{
	"train":             true,
	"val":               true,
	"test":              true,
	"untouched_holdout": true,
}

// AuditLedgerChronologyAndSplits ensures every ledger prompt carries a valid split
// label, non-empty prompt text, non-empty family identifier, and consistent corpus tallies.
func AuditLedgerChronologyAndSplits(b *bundle.Bundle) (ChronologicalAuditSummary, string, error) {
	summary := ChronologicalAuditSummary{}
	splitCounts := make(map[string]int)
	cats := make(map[string]struct{})

	for _, entry := range b.PromptLedger {
		summary.LedgerPromptsChecked++
		if !allowedSplits[entry.Split] {
			return summary, "INVALID_SPLIT_LABEL", fmt.Errorf(
				"prompt %s has unrecognized split %q",
				entry.PromptID, entry.Split,
			)
		}
		splitCounts[entry.Split]++
		if strings.TrimSpace(entry.FamilyID) == "" {
			return summary, "MISSING_FAMILY_ID", fmt.Errorf(
				"prompt %s has empty family_id",
				entry.PromptID,
			)
		}
		if strings.TrimSpace(entry.PromptText) == "" {
			return summary, "EMPTY_PROMPT_TEXT", fmt.Errorf(
				"prompt %s has empty prompt_text",
				entry.PromptID,
			)
		}
		cats[entry.Category] = struct{}{}
	}

	if b.Corpus.PromptCount > 0 && summary.LedgerPromptsChecked != b.Corpus.PromptCount {
		return summary, "CORPUS_PROMPT_COUNT_MISMATCH", fmt.Errorf(
			"prompt_ledger count %d != corpus_report prompt_count %d",
			summary.LedgerPromptsChecked, b.Corpus.PromptCount,
		)
	}

	for splitName, observed := range splitCounts {
		if expected, ok := b.Corpus.SplitCounts[splitName]; ok && expected != observed {
			return summary, "SPLIT_COUNT_MISMATCH", fmt.Errorf(
				"split %s ledger count %d != corpus_report count %d",
				splitName, observed, expected,
			)
		}
	}

	summary.DistinctSplits = len(splitCounts)
	summary.ObservedCategories = len(cats)
	return summary, "", nil
}

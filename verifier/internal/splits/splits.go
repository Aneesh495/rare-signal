package splits

import (
	"fmt"
	"strings"

	"github.com/Aneesh495/rare-signal/verifier/internal/bundle"
)

func VerifyCorpusAndSplits(b *bundle.Bundle) (string, error) {
	if len(b.PromptLedger) < 1000 {
		return "INSUFFICIENT_PROMPTS", fmt.Errorf("prompt ledger has %d entries (< 1000)", len(b.PromptLedger))
	}
	if len(b.PromptLedger) != b.Corpus.PromptCount {
		return "CORPUS_COUNT_MISMATCH", fmt.Errorf("ledger count %d != corpus_report %d", len(b.PromptLedger), b.Corpus.PromptCount)
	}
	cats := make(map[string]struct{})
	famSplits := make(map[string]map[string]struct{})
	trainValTexts := make(map[string]struct{})
	evalTexts := make(map[string]struct{})

	for _, p := range b.PromptLedger {
		cats[p.Category] = struct{}{}
		if famSplits[p.FamilyID] == nil {
			famSplits[p.FamilyID] = make(map[string]struct{})
		}
		famSplits[p.FamilyID][p.Split] = struct{}{}
		norm := strings.ToLower(strings.TrimSpace(p.PromptText))
		if p.Split == "train" || p.Split == "val" {
			trainValTexts[norm] = struct{}{}
		} else if p.Split == "test" || p.Split == "untouched_holdout" {
			evalTexts[norm] = struct{}{}
		}
	}

	if len(cats) < 8 {
		return "INSUFFICIENT_CATEGORIES", fmt.Errorf("only %d categories (< 8)", len(cats))
	}
	for fid, spSet := range famSplits {
		if len(spSet) > 1 {
			return "SPLIT_LEAKAGE", fmt.Errorf("family_id %s spans multiple splits", fid)
		}
	}
	for txt := range evalTexts {
		if _, exists := trainValTexts[txt]; exists {
			return "SPLIT_LEAKAGE", fmt.Errorf("prompt surface leaked across train/eval: %s", txt)
		}
	}
	if !b.RarityEval.LeakageAudit.Passed {
		return "LEAKAGE_AUDIT_FAILED", fmt.Errorf("rarity_eval leakage_audit.passed is false")
	}
	return "", nil
}

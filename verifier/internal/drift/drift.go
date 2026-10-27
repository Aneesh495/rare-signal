package drift

import (
	"fmt"

	"github.com/Aneesh495/rare-signal/verifier/internal/bundle"
)

// SplitDriftStats captures category diversity and split cardinality bounds across prompts.
type SplitDriftStats struct {
	TrainCount      int
	ValCount        int
	TestCount       int
	HoldoutCount    int
	UniqueCatsTest  int
	ZeroValidAlerts int
}

// AuditSplitBalanceAndCategoryCoverage ensures evaluation splits retain meaningful
// category coverage and strict non-empty membership across train/val/test partitions.
func AuditSplitBalanceAndCategoryCoverage(b *bundle.Bundle) (SplitDriftStats, string, error) {
	stats := SplitDriftStats{}
	catsTest := make(map[string]struct{})
	catsTrain := make(map[string]struct{})

	for _, p := range b.PromptLedger {
		switch p.Split {
		case "train":
			stats.TrainCount++
			catsTrain[p.Category] = struct{}{}
		case "val":
			stats.ValCount++
		case "test":
			stats.TestCount++
			catsTest[p.Category] = struct{}{}
		case "untouched_holdout":
			stats.HoldoutCount++
			catsTest[p.Category] = struct{}{}
		}
		if p.HasZeroValidAnswers {
			stats.ZeroValidAlerts++
		}
	}

	stats.UniqueCatsTest = len(catsTest)
	if stats.TrainCount == 0 || stats.ValCount == 0 || stats.TestCount == 0 {
		return stats, "EMPTY_EVALUATION_SPLIT", fmt.Errorf(
			"non-empty train/val/test splits required (got train=%d val=%d test=%d)",
			stats.TrainCount, stats.ValCount, stats.TestCount)
	}
	if len(catsTrain) < 6 {
		return stats, "INSUFFICIENT_TRAIN_CATEGORIES", fmt.Errorf(
			"train split covers only %d categories, expected >= 6", len(catsTrain))
	}
	if stats.UniqueCatsTest < 6 {
		return stats, "INSUFFICIENT_TEST_CATEGORIES", fmt.Errorf(
			"test/holdout splits cover only %d categories, expected >= 6", stats.UniqueCatsTest)
	}
	return stats, "", nil
}

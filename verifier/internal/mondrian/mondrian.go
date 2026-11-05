package mondrian

import (
	"fmt"

	"github.com/Aneesh495/rare-signal/verifier/internal/bundle"
)

// CategoryDistributionStats tracks entity and prompt spread across domain categories.
type CategoryDistributionStats struct {
	CategoryCount      int
	MinPromptsPerCat   int
	MaxPromptsPerCat   int
	ZeroValidPrompts   int
	MultiLingualCounts int
}

// VerifyCategoryRepresentation checks that the corpus spans at least 8 distinct trivia
// categories and preserves zero-valid challenge probes and multilingual prompts.
func VerifyCategoryRepresentation(b *bundle.Bundle) (CategoryDistributionStats, string, error) {
	stats := CategoryDistributionStats{}
	byCat := make(map[string]int)
	for _, p := range b.PromptLedger {
		byCat[p.Category]++
		if p.HasZeroValidAnswers {
			stats.ZeroValidPrompts++
		}
	}
	stats.CategoryCount = len(byCat)
	if stats.CategoryCount < 8 {
		return stats, "MONDRIAN_CATEGORY_COLLAPSE", fmt.Errorf(
			"only %d distinct categories represented across corpus", stats.CategoryCount)
	}
	first := true
	for _, cnt := range byCat {
		if first || cnt < stats.MinPromptsPerCat {
			stats.MinPromptsPerCat = cnt
		}
		if first || cnt > stats.MaxPromptsPerCat {
			stats.MaxPromptsPerCat = cnt
		}
		first = false
	}
	if b.Corpus.MultilingualCount < 5 {
		return stats, "INSUFFICIENT_MULTILINGUAL_PROMPTS", fmt.Errorf(
			"expected >= 5 multilingual challenge prompts, got %d", b.Corpus.MultilingualCount)
	}
	stats.MultiLingualCounts = b.Corpus.MultilingualCount
	return stats, "", nil
}

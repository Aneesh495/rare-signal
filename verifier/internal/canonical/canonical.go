package canonical

import (
	"fmt"
	"math"
	"strings"

	"github.com/Aneesh495/rare-signal/verifier/internal/bundle"
)

func VerifyNoAliasDoubleCountAndConfidence(b *bundle.Bundle) (string, error) {
	ledgerByID := make(map[string]bundle.PromptLedgerEntry, len(b.PromptLedger))
	for _, entry := range b.PromptLedger {
		ledgerByID[entry.PromptID] = entry
	}

	for _, sample := range b.Ranked.Samples {
		seenIDs := make(map[string]struct{})
		seenNames := make(map[string]struct{})

		ledgerEntry, hasLedger := ledgerByID[sample.PromptID]
		expectedSet := make(map[string]struct{})
		if hasLedger {
			for _, id := range ledgerEntry.ExpectedAnswerIDs {
				expectedSet[id] = struct{}{}
			}
		}

		for _, cand := range sample.Response.Candidates {
			if _, dup := seenIDs[cand.CanonicalID]; dup {
				return "ALIAS_DOUBLE_COUNT", fmt.Errorf("duplicate canonical_id %s in prompt %s", cand.CanonicalID, sample.PromptID)
			}
			seenIDs[cand.CanonicalID] = struct{}{}

			normAns := strings.ToLower(strings.TrimSpace(cand.ExactAnswerString))
			if _, dupName := seenNames[normAns]; dupName {
				return "ALIAS_DOUBLE_COUNT", fmt.Errorf("duplicate answer surface '%s' in prompt %s", cand.ExactAnswerString, sample.PromptID)
			}
			seenNames[normAns] = struct{}{}

			if cand.PAccepted < 0.0 || cand.PAccepted > 1.0 || math.IsNaN(cand.PAccepted) {
				return "INVALID_PROBABILITY", fmt.Errorf("out-of-range p_accepted %.4f", cand.PAccepted)
			}
			if len(cand.PTierGivenAccepted) != 5 {
				return "INVALID_TIER_DIST", fmt.Errorf("tier distribution length %d != 5", len(cand.PTierGivenAccepted))
			}
			sumTier := 0.0
			for _, pt := range cand.PTierGivenAccepted {
				sumTier += pt
			}
			if math.Abs(sumTier-1.0) > 0.02 {
				return "INVALID_TIER_DIST", fmt.Errorf("tier distribution sum %.4f != 1.0", sumTier)
			}

			// Unsupported confidence check: invalid/opposed candidate claiming high acceptance
			if len(cand.EvidenceAgainst) > 0 && cand.PAccepted >= 0.85 {
				return "UNSUPPORTED_CONFIDENCE", fmt.Errorf("candidate %s has %d opposing evidence items yet claims p_accepted=%.3f", cand.CanonicalID, len(cand.EvidenceAgainst), cand.PAccepted)
			}
			if hasLedger && !sample.HasZeroValidAnswers {
				if _, ok := expectedSet[cand.CanonicalID]; !ok && cand.PAccepted >= 0.90 {
					return "UNSUPPORTED_CONFIDENCE", fmt.Errorf("candidate %s outside eligible set claims p_accepted=%.3f", cand.CanonicalID, cand.PAccepted)
				}
			}
		}
	}
	return "", nil
}

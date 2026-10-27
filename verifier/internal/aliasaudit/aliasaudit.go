package aliasaudit

import (
	"fmt"
	"strings"

	"github.com/Aneesh495/rare-signal/verifier/internal/bundle"
)

// AliasAuditSummary reports disambiguated surfaces and canonical hygiene checks.
type AliasAuditSummary struct {
	TotalCandidatesChecked int
	DisambiguatedCount     int
	DistinctCanonicalIDs   int
}

// VerifyAliasAndHomonymIntegrity checks that candidates in ranked output carry
// non-empty canonical IDs, normalized exact strings, and explicit parenthetical
// or disambiguated tags when homonym surfaces appear.
func VerifyAliasAndHomonymIntegrity(b *bundle.Bundle) (AliasAuditSummary, string, error) {
	sum := AliasAuditSummary{}
	seenIDs := make(map[string]struct{})
	surfaceToIDs := make(map[string]map[string]struct{})

	for _, smp := range b.Ranked.Samples {
		for _, cand := range smp.Response.Candidates {
			sum.TotalCandidatesChecked++
			if strings.TrimSpace(cand.CanonicalID) == "" || strings.TrimSpace(cand.ExactAnswerString) == "" {
				return sum, "BLANK_CANONICAL_CANDIDATE", fmt.Errorf(
					"prompt %s has candidate with blank canonical_id or exact_answer_string", smp.PromptID)
			}
			seenIDs[cand.CanonicalID] = struct{}{}
			normSurface := strings.ToLower(strings.TrimSpace(cand.ExactAnswerString))
			if surfaceToIDs[normSurface] == nil {
				surfaceToIDs[normSurface] = make(map[string]struct{})
			}
			surfaceToIDs[normSurface][cand.CanonicalID] = struct{}{}
			if strings.Contains(cand.ExactAnswerString, "(") && strings.Contains(cand.ExactAnswerString, ")") {
				sum.DisambiguatedCount++
			}
		}
	}
	sum.DistinctCanonicalIDs = len(seenIDs)

	// Any exact_answer_string displayed identically for >=2 distinct canonical entities
	// without disambiguation is a UI ambiguity leak.
	for surf, idSet := range surfaceToIDs {
		if len(idSet) > 1 && !strings.Contains(surf, "(") {
			return sum, "UNQUALIFIED_HOMONYM_SURFACE", fmt.Errorf(
				"display surface %q maps ambiguously to %d canonical entities without parenthetical qualifier",
				surf, len(idSet))
		}
	}
	return sum, "", nil
}

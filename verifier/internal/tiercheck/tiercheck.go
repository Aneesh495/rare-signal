package tiercheck

import (
	"fmt"

	"github.com/Aneesh495/rare-signal/verifier/internal/bundle"
)

// TierIntegrityStats summarizes prompt ledger tier assignment consistency checks.
type TierIntegrityStats struct {
	LedgerPromptsChecked int
	TierAssignmentsCount int
	TopEditorialCount    int
}

// VerifyLedgerTierConsistency validates that every prompt ledger entry assigns valid
// 1..5 tiers to expected entities and every top_editorial_id belongs to expected_answer_ids.
func VerifyLedgerTierConsistency(b *bundle.Bundle) (TierIntegrityStats, string, error) {
	st := TierIntegrityStats{}
	for _, p := range b.PromptLedger {
		st.LedgerPromptsChecked++
		expSet := make(map[string]struct{}, len(p.ExpectedAnswerIDs))
		for _, cid := range p.ExpectedAnswerIDs {
			expSet[cid] = struct{}{}
		}
		for cid, tier := range p.TierAssignments {
			st.TierAssignmentsCount++
			if tier < 1 || tier > 5 {
				return st, "INVALID_LEDGER_TIER", fmt.Errorf(
					"prompt %s entity %s has tier=%d outside 1..5", p.PromptID, cid, tier)
			}
			if _, ok := expSet[cid]; !ok {
				return st, "ORPHAN_TIER_ASSIGNMENT", fmt.Errorf(
					"prompt %s assigns tier to %s absent from expected_answer_ids", p.PromptID, cid)
			}
		}
		for _, topID := range p.TopEditorialIDs {
			st.TopEditorialCount++
			if _, ok := expSet[topID]; !ok {
				return st, "TOP_EDITORIAL_NOT_IN_EXPECTED", fmt.Errorf(
					"prompt %s lists top_editorial_id %s absent from expected_answer_ids", p.PromptID, topID)
			}
		}
	}
	return st, "", nil
}

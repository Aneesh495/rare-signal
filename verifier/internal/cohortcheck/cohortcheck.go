package cohortcheck

import (
	"fmt"

	"github.com/Aneesh495/rare-signal/verifier/internal/bundle"
)

// MissCaseAudit holds statistics from auditing popularity-vs-editorial miss cases.
type MissCaseAudit struct {
	TotalCases        int
	MaxPopTierInCases int
}

// VerifyPopularityMissCases ensures every reported popularity miss case legitimately reflects
// higher estimated familiarity on a sub-top-tier popularity pick compared against the Top Editorial pick.
func VerifyPopularityMissCases(b *bundle.Bundle) (MissCaseAudit, string, error) {
	audit := MissCaseAudit{}
	for _, mc := range b.RarityEval.MissCases {
		audit.TotalCases++
		if mc.PopularityPickRealizedTier >= 5 {
			return audit, "COHORT_MISS_CASE_CONTRADICTION", fmt.Errorf(
				"miss case %s reports realized tier=%d (not a miss relative to top tier 5)",
				mc.PromptID, mc.PopularityPickRealizedTier)
		}
		if mc.PopularityPickFamiliarity > mc.TopEditorialFamiliarity+1e-6 {
			return audit, "COHORT_FAMILIARITY_INVERSION", fmt.Errorf(
				"miss case %s lower-popularity pick familiarity %.3f > top editorial familiarity %.3f",
				mc.PromptID, mc.PopularityPickFamiliarity, mc.TopEditorialFamiliarity)
		}
		if mc.PopularityPickRealizedTier > audit.MaxPopTierInCases {
			audit.MaxPopTierInCases = mc.PopularityPickRealizedTier
		}
	}
	return audit, "", nil
}

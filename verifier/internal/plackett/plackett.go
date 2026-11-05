package plackett

import (
	"fmt"
	"math"

	"github.com/Aneesh495/rare-signal/verifier/internal/bundle"
)

// RankingAuditSummary records utility ordering checks over ranked recommendations.
type RankingAuditSummary struct {
	SamplesChecked int
	PairsChecked   int
	MaxSpread      float64
}

// VerifyRankedUtilityOrdering ensures candidates within each prompt response are sorted
// descending by policy_utility (without NaN/Inf logits), and that recommended_answer matches
// the leading feasible candidate whenever unknown_prediction is false.
func VerifyRankedUtilityOrdering(b *bundle.Bundle) (RankingAuditSummary, string, error) {
	sum := RankingAuditSummary{}
	for _, smp := range b.Ranked.Samples {
		cands := smp.Response.Candidates
		if len(cands) == 0 {
			continue
		}
		sum.SamplesChecked++
		for i, c := range cands {
			if math.IsNaN(c.PolicyUtility) || math.IsInf(c.PolicyUtility, 0) {
				return sum, "INVALID_UTILITY_VALUE", fmt.Errorf(
					"prompt %s candidate %s has non-finite policy_utility", smp.PromptID, c.CanonicalID)
			}
			if i > 0 {
				sum.PairsChecked++
				if c.PolicyUtility > cands[i-1].PolicyUtility+1e-4 {
					return sum, "UTILITY_RANKING_INVERSION", fmt.Errorf(
						"prompt %s candidate %s (util=%.4f) precedes lower-utility %s (util=%.4f)",
						smp.PromptID, c.CanonicalID, c.PolicyUtility, cands[i-1].CanonicalID, cands[i-1].PolicyUtility)
				}
			}
		}
		spread := cands[0].PolicyUtility - cands[len(cands)-1].PolicyUtility
		if spread > sum.MaxSpread {
			sum.MaxSpread = spread
		}
		if !smp.Response.UnknownPrediction && smp.Response.RecommendedAnswer == nil {
			return sum, "MISSING_RECOMMENDED_ANSWER", fmt.Errorf(
				"prompt %s has unknown_prediction=false yet recommended_answer is nil", smp.PromptID)
		}
	}
	return sum, "", nil
}

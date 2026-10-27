package conformal

import (
	"fmt"
	"math"

	"github.com/Aneesh495/rare-signal/verifier/internal/bundle"
)

// TierProbabilityStats tracks simplex and monotonicity invariants on ranked candidates.
type TierProbabilityStats struct {
	CheckedCandidates int
	MaxSimplexError   float64
	MaxDepthMismatch  int
}

// VerifySimplexAndRiskMonotonicity audits every candidate estimate across ranked samples
// ensuring tier distributions conserve probability mass, probabilities stay in [0,1],
// CVaR does not exceed expected points, and depth_metres matches 10m/pt rounding.
func VerifySimplexAndRiskMonotonicity(b *bundle.Bundle) (TierProbabilityStats, string, error) {
	stats := TierProbabilityStats{}
	depthPerPt := b.Ranked.ScoringRules.DepthMetresPerPoint
	if depthPerPt <= 0 {
		depthPerPt = 10
	}

	for _, smp := range b.Ranked.Samples {
		for _, cand := range smp.Response.Candidates {
			stats.CheckedCandidates++
			if cand.PAccepted < -1e-6 || cand.PAccepted > 1.0+1e-6 {
				return stats, "PROBABILITY_RANGE_VIOLATION", fmt.Errorf(
					"prompt %s candidate %s has p_accepted=%.6f outside [0,1]",
					smp.PromptID, cand.CanonicalID, cand.PAccepted)
			}
			if cand.PTopGivenAccepted < -1e-6 || cand.PTopGivenAccepted > 1.0+1e-6 {
				return stats, "PROBABILITY_RANGE_VIOLATION", fmt.Errorf(
					"prompt %s candidate %s has p_top=%.6f outside [0,1]",
					smp.PromptID, cand.CanonicalID, cand.PTopGivenAccepted)
			}
			if len(cand.PTierGivenAccepted) != b.Ranked.ScoringRules.TierCount {
				return stats, "TIER_VECTOR_LENGTH_MISMATCH", fmt.Errorf(
					"prompt %s candidate %s tier vector length=%d expected=%d",
					smp.PromptID, cand.CanonicalID, len(cand.PTierGivenAccepted), b.Ranked.ScoringRules.TierCount)
			}
			sum := 0.0
			for i, p := range cand.PTierGivenAccepted {
				if p < -1e-6 || p > 1.0+1e-6 || math.IsNaN(p) {
					return stats, "TIER_PROB_INVALID", fmt.Errorf(
						"prompt %s candidate %s tier[%d]=%.6f invalid",
						smp.PromptID, cand.CanonicalID, i, p)
				}
				sum += p
			}
			errMass := math.Abs(sum - 1.0)
			if errMass > stats.MaxSimplexError {
				stats.MaxSimplexError = errMass
			}
			if errMass > 5e-3 {
				return stats, "TIER_SIMPLEX_CONSERVATION_ERROR", fmt.Errorf(
					"prompt %s candidate %s tier probs sum=%.6f != 1.0",
					smp.PromptID, cand.CanonicalID, sum)
			}
			if cand.CVarPoints > cand.ExpectedPoints+0.05 {
				return stats, "CVAR_MONOTONICITY_VIOLATION", fmt.Errorf(
					"prompt %s candidate %s CVaR=%.3f > expected_points=%.3f",
					smp.PromptID, cand.CanonicalID, cand.CVarPoints, cand.ExpectedPoints)
			}
			expectedDepth := int(math.Round(cand.ExpectedPoints * float64(depthPerPt)))
			diff := cand.ExpectedDepthMetres - expectedDepth
			if diff < 0 {
				diff = -diff
			}
			if diff > stats.MaxDepthMismatch {
				stats.MaxDepthMismatch = diff
			}
			if diff > depthPerPt {
				return stats, "DEPTH_CONVERSION_VIOLATION", fmt.Errorf(
					"prompt %s candidate %s depth=%dm incompatible with expected_points=%.2f",
					smp.PromptID, cand.CanonicalID, cand.ExpectedDepthMetres, cand.ExpectedPoints)
			}
		}
	}
	return stats, "", nil
}

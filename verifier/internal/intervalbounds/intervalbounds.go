package intervalbounds

import (
	"fmt"

	"github.com/Aneesh495/rare-signal/verifier/internal/bundle"
)

// IntervalStats summarizes bounded point and CVaR safety checks across samples.
type IntervalStats struct {
	CandidatesVerified int
	MaxExpectedPoints  float64
}

// VerifyScoreAndRiskBounds ensures expected_points stays bounded by [0, maxTierPoint]
// and CVaR stays non-negative across every candidate row.
func VerifyScoreAndRiskBounds(b *bundle.Bundle) (IntervalStats, string, error) {
	stats := IntervalStats{}
	maxPts := 100.0
	if len(b.Ranked.ScoringRules.TierPoints) > 0 {
		last := b.Ranked.ScoringRules.TierPoints[len(b.Ranked.ScoringRules.TierPoints)-1]
		if last > 0 {
			maxPts = float64(last)
		}
	}

	for _, smp := range b.Ranked.Samples {
		for _, c := range smp.Response.Candidates {
			stats.CandidatesVerified++
			if c.ExpectedPoints < -1e-4 || c.ExpectedPoints > maxPts+1e-2 {
				return stats, "EXPECTED_POINTS_OUT_OF_RANGE", fmt.Errorf(
					"prompt %s candidate %s expected_points=%.3f outside [0, %.1f]",
					smp.PromptID, c.CanonicalID, c.ExpectedPoints, maxPts)
			}
			if c.CVarPoints < -1e-4 {
				return stats, "NEGATIVE_CVAR_POINTS", fmt.Errorf(
					"prompt %s candidate %s negative cvar_points=%.3f",
					smp.PromptID, c.CanonicalID, c.CVarPoints)
			}
			if c.ExpectedPoints > stats.MaxExpectedPoints {
				stats.MaxExpectedPoints = c.ExpectedPoints
			}
		}
	}
	return stats, "", nil
}
